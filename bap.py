'''
Binding Affinity Prediction (BAP) Model
TCR-Epitope Binding Prediction using Neural Networks
Implements TCR split and epitope split as per ATM-TCR paper
'''

import sys
import time
import os
import argparse
import warnings
import numpy as np
import pandas as pd
from tqdm import tqdm
import tensorflow as tf
from numpy import mean, std
from tensorflow import keras
from tensorflow.keras.models import Sequential, Model
from tensorflow.keras.layers import Dense, Dropout, Input, BatchNormalization, concatenate, Activation
from sklearn.metrics import (
    accuracy_score, roc_auc_score, precision_score, 
    recall_score, f1_score, precision_recall_fscore_support
)
from sklearn.model_selection import RepeatedKFold, train_test_split
from tensorflow.keras.callbacks import EarlyStopping

warnings.filterwarnings('ignore')
warnings.simplefilter(action='ignore', category=FutureWarning)
os.environ["CUDA_DEVICE_ORDER"]="PCI_BUS_ID"


def load_vocabulary(vocab_file):
    """Load vocabulary from file and create token-to-index mapping."""
    vocab = {}
    with open(vocab_file, 'r') as f:
        for idx, token in enumerate(f):
            token = token.strip()
            vocab[token] = idx
    return vocab


def encode_sequence(sequence, vocab, max_length=None):
    """
    Encode a sequence using the provided vocabulary.
    Unknown tokens are mapped to <UNK> (index 2).
    """
    unk_idx = vocab.get('<UNK>', 2)
    encoded = [vocab.get(token, unk_idx) for token in sequence]
    
    if max_length:
        if len(encoded) < max_length:
            # Pad with <S> (start token, index 0)
            pad_idx = vocab.get('<S>', 0)
            encoded = encoded + [pad_idx] * (max_length - len(encoded))
        else:
            encoded = encoded[:max_length]
    
    return np.array(encoded, dtype=np.int32)


def load_and_prepare_data(csv_path, train_vocab_path, heldout_vocab_path):
    """
    Load CSV data and prepare for model training.
    Returns dataframe with encoded sequences.
    """
    # Load vocabularies
    train_vocab = load_vocabulary(train_vocab_path)
    heldout_vocab = load_vocabulary(heldout_vocab_path)
    
    # Merge vocabularies - use tokens from both
    full_vocab = {**train_vocab}
    for token, idx in heldout_vocab.items():
        if token not in full_vocab:
            full_vocab[token] = idx
    
    print(f"Vocabulary size: {len(full_vocab)}")
    
    # Load data
    df = pd.read_csv(csv_path)
    print(f"Loaded {len(df)} TCR-epitope pairs")
    
    # Determine max lengths for padding
    max_tcr_len = df['tcr'].apply(len).max()
    max_epi_len = df['epi'].apply(len).max()
    
    print(f"Max TCR length: {max_tcr_len}, Max epitope length: {max_epi_len}")
    
    # Encode sequences with progress bar
    print("Encoding TCR sequences...")
    tqdm.pandas(desc="TCR encoding")
    df['tcr_encoded'] = df['tcr'].progress_apply(lambda x: encode_sequence(x, full_vocab, max_tcr_len))
    
    print("Encoding epitope sequences...")
    tqdm.pandas(desc="Epitope encoding")
    df['epi_encoded'] = df['epi'].progress_apply(lambda x: encode_sequence(x, full_vocab, max_epi_len))
    
    return df, full_vocab, max_tcr_len, max_epi_len


def load_data_split(dat, split_type, seed):
    """
    Split data into training and testing sets.
    Implements TCR split and epitope split as per ATM-TCR paper.
    
    split_type: 'random', 'tcr', or 'epi'
    """
    n_fold = 5
    idx_test_fold = 0
    
    x_pep = dat['epi'].values
    x_tcr = dat['tcr'].values
    
    if split_type == 'random':
        n_total = len(x_pep)
        idx_list = np.arange(n_total)
    elif split_type == 'epi':
        unique_peptides = np.unique(x_pep)
        n_total = len(unique_peptides)
        idx_list = np.arange(n_total)
    elif split_type == 'tcr':
        unique_tcrs = np.unique(x_tcr)
        n_total = len(unique_tcrs)
        idx_list = np.arange(n_total)
    else:
        raise ValueError(f"Unknown split_type: {split_type}")
    
    # Shuffle indices
    np.random.seed(seed)
    idx_shuffled = idx_list.copy()
    np.random.shuffle(idx_shuffled)
    
    # Determine data split from folds
    n_test = int(round(n_total / n_fold))
    test_fold_start_index = idx_test_fold * n_test
    test_fold_end_index = (idx_test_fold + 1) * n_test
    
    idx_test = None
    idx_train = None
    
    if split_type == 'random':
        # Simple random split
        idx_test = idx_shuffled[test_fold_start_index:test_fold_end_index]
        idx_train = list(set(idx_shuffled).difference(set(idx_test)))
    
    elif split_type == 'epi':
        # Split by epitope
        idx_test_epi = idx_shuffled[test_fold_start_index:test_fold_end_index]
        test_epitopes = set(unique_peptides[idx_test_epi])
        idx_test = [index for index, epi in enumerate(x_pep) if epi in test_epitopes]
        idx_train = list(set(range(len(x_pep))).difference(set(idx_test)))
    
    elif split_type == 'tcr':
        # Split by TCR
        idx_test_tcr = idx_shuffled[test_fold_start_index:test_fold_end_index]
        test_tcrs = set(unique_tcrs[idx_test_tcr])
        idx_test = [index for index, tcr in enumerate(x_tcr) if tcr in test_tcrs]
        idx_train = list(set(range(len(x_tcr))).difference(set(idx_test)))
    
    # Prepare data
    testData = dat.iloc[idx_test, :].reset_index(drop=True)
    trainData = dat.iloc[idx_train, :].reset_index(drop=True)
    
    print('=' * 50)
    print('Data Split Info:')
    print(f'Number of overlapping TCRs: {len(set(trainData.tcr).intersection(set(testData.tcr)))}')
    print(f'Number of overlapping epitopes: {len(set(trainData.epi).intersection(set(testData.epi)))}')
    print(f'Training set size: {len(trainData)}')
    print(f'Testing set size: {len(testData)}')
    print('=' * 50)
    
    # Extract numpy arrays
    X1_train = np.array(trainData['tcr_encoded'].tolist())
    X2_train = np.array(trainData['epi_encoded'].tolist())
    y_train = np.array(trainData['binding'].tolist())
    
    X1_test = np.array(testData['tcr_encoded'].tolist())
    X2_test = np.array(testData['epi_encoded'].tolist())
    y_test = np.array(testData['binding'].tolist())
    
    return X1_train, X2_train, y_train, X1_test, X2_test, y_test, testData, trainData


def build_model(X1_train_shape, X2_train_shape):
    """
    Build the dual-input neural network model.
    Takes TCR and epitope encodings and predicts binding affinity.
    """
    # Define two sets of inputs for TCR and epitope
    inputA = Input(shape=(X1_train_shape,), name='tcr_input')
    inputB = Input(shape=(X2_train_shape,), name='epi_input')
    
    # TCR processing branch
    x = Dense(128, kernel_initializer='he_uniform')(inputA)
    x = BatchNormalization()(x)
    x = Dropout(0.3)(x)
    x = Activation('relu')(x)
    x = Dense(64, kernel_initializer='he_uniform')(x)
    x = BatchNormalization()(x)
    x = Dropout(0.3)(x)
    x = Activation('relu')(x)
    
    # Epitope processing branch
    y = Dense(128, kernel_initializer='he_uniform')(inputB)
    y = BatchNormalization()(y)
    y = Dropout(0.3)(y)
    y = Activation('relu')(y)
    y = Dense(64, kernel_initializer='he_uniform')(y)
    y = BatchNormalization()(y)
    y = Dropout(0.3)(y)
    y = Activation('relu')(y)
    
    # Concatenate the two branches
    combined = concatenate([x, y])
    
    # Fully connected layers
    z = Dense(128, kernel_initializer='he_uniform')(combined)
    z = BatchNormalization()(z)
    z = Dropout(0.3)(z)
    z = Activation('relu')(z)
    z = Dense(64)(z)
    z = BatchNormalization()(z)
    z = Dropout(0.2)(z)
    z = Activation('relu')(z)
    z = Dense(1, activation='sigmoid')(z)
    
    # Create model
    model = Model(inputs=[inputA, inputB], outputs=z)
    model.compile(loss='binary_crossentropy', optimizer='adam', metrics=['accuracy'])
    
    return model


def train_and_evaluate(X1_train, X2_train, y_train, X1_test, X2_test, y_test, run_num, split_type):
    """
    Train model and evaluate on test set.
    Returns metrics: AUC, Recall, Precision, F1 score.
    """
    # Build model
    model = build_model(X1_train.shape[1], X2_train.shape[1])
    
    # Early stopping callback
    es = EarlyStopping(monitor='val_loss', mode='min', verbose=0, patience=15)
    
    # Train model
    print(f"Training model (Run {run_num}) on {split_type} split...")
    history = model.fit(
        [X1_train, X2_train], y_train,
        validation_split=0.2,
        epochs=100,
        batch_size=32,
        callbacks=[es],
        verbose=0
    )
    
    # Predict on test set
    y_pred_proba = model.predict([X1_test, X2_test], verbose=0)
    y_pred = (y_pred_proba >= 0.5).astype(int).flatten()
    
    # Calculate metrics
    auc = roc_auc_score(y_test, y_pred_proba)
    recall = recall_score(y_test, y_pred, zero_division=0)
    precision = precision_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    
    # Training loss
    train_loss = history.history['loss'][-1]
    val_loss = history.history['val_loss'][-1]
    
    return {
        'auc': auc,
        'recall': recall,
        'precision': precision,
        'f1': f1,
        'train_loss': train_loss,
        'val_loss': val_loss,
        'num_params': model.count_params()
    }


def run_experiment(csv_path, train_vocab_path, heldout_vocab_path, split_type, num_runs=5):
    """
    Run complete experiment with multiple runs and both data splits.
    """
    print(f"\n{'='*60}")
    print(f"Running experiment with {split_type} split")
    print(f"{'='*60}\n")
    
    # Load and prepare data once
    df, vocab, max_tcr_len, max_epi_len = load_and_prepare_data(
        csv_path, train_vocab_path, heldout_vocab_path
    )
    
    # Store results
    results = {
        'auc': [],
        'recall': [],
        'precision': [],
        'f1': [],
        'train_loss': [],
        'val_loss': [],
        'num_params': None
    }
    
    # Run multiple times with different seeds
    for run in range(num_runs):
        seed = 42 + run
        X1_train, X2_train, y_train, X1_test, X2_test, y_test, _, _ = load_data_split(
            df, split_type, seed
        )
        
        metrics = train_and_evaluate(
            X1_train, X2_train, y_train, X1_test, X2_test, y_test, 
            run + 1, split_type
        )
        
        for key in results:
            if key != 'num_params':
                results[key].append(metrics[key])
            else:
                results['num_params'] = metrics[key]
    
    # Print summary statistics
    print(f"\n{'='*60}")
    print(f"Results Summary for {split_type} split")
    print(f"{'='*60}")
    print(f"Number of model parameters: {results['num_params']}")
    print(f"\nMetrics (Mean ± Std across {num_runs} runs):")
    print(f"  AUC:       {mean(results['auc']):.4f} ± {std(results['auc']):.4f}")
    print(f"  Recall:    {mean(results['recall']):.4f} ± {std(results['recall']):.4f}")
    print(f"  Precision: {mean(results['precision']):.4f} ± {std(results['precision']):.4f}")
    print(f"  F1 Score:  {mean(results['f1']):.4f} ± {std(results['f1']):.4f}")
    print(f"\nLoss Metrics (Mean across {num_runs} runs):")
    print(f"  Train Loss: {mean(results['train_loss']):.4f}")
    print(f"  Val Loss:   {mean(results['val_loss']):.4f}")
    print(f"{'='*60}\n")
    
    return results


def main(csv_path, train_vocab_path, heldout_vocab_path, split_type='tcr', num_runs=5, gpu='0'):
    """
    Main function to run the Binding Affinity Prediction model.
    """
    os.environ["CUDA_VISIBLE_DEVICES"] = gpu
    
    if split_type == 'both':
        # Run both TCR and epitope splits
        results_tcr = run_experiment(csv_path, train_vocab_path, heldout_vocab_path, 'tcr', num_runs)
        results_epi = run_experiment(csv_path, train_vocab_path, heldout_vocab_path, 'epi', num_runs)
        return results_tcr, results_epi
    else:
        results = run_experiment(csv_path, train_vocab_path, heldout_vocab_path, split_type, num_runs)
        return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Binding Affinity Prediction for TCR-Epitope pairs')
    parser.add_argument('--csv', type=str, default='BindingAffinityPrediction/TCREpitopePairs.csv',
                        help='Path to TCR-epitope pairs CSV file')
    parser.add_argument('--train_vocab', type=str, default='data/train_vocab.txt',
                        help='Path to training vocabulary file')
    parser.add_argument('--heldout_vocab', type=str, default='data/heldout_vocab.txt',
                        help='Path to heldout vocabulary file')
    parser.add_argument('--split', type=str, default='both', choices=['tcr', 'epi', 'random', 'both'],
                        help='Data split strategy: tcr, epi, random, or both')
    parser.add_argument('--runs', type=int, default=5,
                        help='Number of repeated runs')
    parser.add_argument('--gpu', type=str, default='0',
                        help='GPU device ID')
    
    args = parser.parse_args()
    
    # Run main experiment
    main(args.csv, args.train_vocab, args.heldout_vocab, args.split, args.runs, args.gpu)
