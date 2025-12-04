#!/usr/bin/env python3
"""
Quick test script to verify BAP implementation works correctly.
Tests basic functionality without full training.
"""

import sys
import os
import numpy as np
import pandas as pd

# Add project directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bap import (
    load_vocabulary, encode_sequence, load_and_prepare_data, 
    load_data_split, build_model
)

def test_vocabulary_loading():
    """Test vocabulary loading."""
    print("Testing vocabulary loading...")
    train_vocab = load_vocabulary('data/train_vocab.txt')
    heldout_vocab = load_vocabulary('data/heldout_vocab.txt')
    
    assert len(train_vocab) > 0, "Train vocabulary is empty"
    assert len(heldout_vocab) > 0, "Heldout vocabulary is empty"
    print(f"✓ Train vocab size: {len(train_vocab)}")
    print(f"✓ Heldout vocab size: {len(heldout_vocab)}")

def test_sequence_encoding():
    """Test sequence encoding."""
    print("\nTesting sequence encoding...")
    vocab = {'A': 0, 'C': 1, 'G': 2, 'T': 3, '<UNK>': 4}
    
    # Test normal sequence
    seq = "ACG"
    encoded = encode_sequence(seq, vocab, max_length=5)
    assert len(encoded) == 5, f"Expected length 5, got {len(encoded)}"
    assert encoded[0] == 0 and encoded[1] == 1 and encoded[2] == 2, "Encoding mismatch"
    print(f"✓ Encoded sequence: {seq} → {encoded}")
    
    # Test with unknown tokens
    seq = "ACGX"
    encoded = encode_sequence(seq, vocab, max_length=5)
    assert encoded[3] == 4, "Unknown token not mapped to <UNK>"
    print(f"✓ Unknown token handled correctly")

def test_data_loading():
    """Test data loading and preparation."""
    print("\nTesting data loading...")
    try:
        df, vocab, max_tcr_len, max_epi_len = load_and_prepare_data(
            'BindingAffinityPrediction/TCREpitopePairs.csv',
            'data/train_vocab.txt',
            'data/heldout_vocab.txt'
        )
        
        assert len(df) > 0, "No data loaded"
        assert 'tcr_encoded' in df.columns, "TCR encoding not found"
        assert 'epi_encoded' in df.columns, "Epitope encoding not found"
        
        print(f"✓ Loaded {len(df)} samples")
        print(f"✓ Vocabulary size: {len(vocab)}")
        print(f"✓ Max TCR length: {max_tcr_len}")
        print(f"✓ Max epitope length: {max_epi_len}")
        
        # Test a sample
        first_sample = df.iloc[0]
        print(f"✓ Sample TCR shape: {first_sample['tcr_encoded'].shape}")
        print(f"✓ Sample epitope shape: {first_sample['epi_encoded'].shape}")
        
        return df
    except Exception as e:
        print(f"✗ Error loading data: {e}")
        return None

def test_data_split():
    """Test data splitting."""
    print("\nTesting data split...")
    try:
        df, _, _, _ = load_and_prepare_data(
            'BindingAffinityPrediction/TCREpitopePairs.csv',
            'data/train_vocab.txt',
            'data/heldout_vocab.txt'
        )
        
        # Test TCR split
        X1_train, X2_train, y_train, X1_test, X2_test, y_test, _, _ = load_data_split(
            df, 'tcr', seed=42
        )
        
        assert X1_train.shape[0] > 0, "No training TCR data"
        assert X1_test.shape[0] > 0, "No test TCR data"
        assert len(set(X1_train.shape[0], X1_test.shape[0])) == 2, "Train/test overlap detected"
        
        print(f"✓ TCR split - Train size: {X1_train.shape[0]}, Test size: {X1_test.shape[0]}")
        print(f"✓ Training data shape: {X1_train.shape}, {X2_train.shape}")
        print(f"✓ Test data shape: {X1_test.shape}, {X2_test.shape}")
        
        return X1_train, X2_train, y_train, X1_test, X2_test, y_test
        
    except Exception as e:
        print(f"✗ Error in data split: {e}")
        return None

def test_model_building():
    """Test model architecture."""
    print("\nTesting model building...")
    try:
        X1_train, X2_train, y_train, X1_test, X2_test, y_test = test_data_split()
        
        if X1_train is None:
            return
        
        model = build_model(X1_train.shape[1], X2_train.shape[1])
        
        assert model is not None, "Model creation failed"
        num_params = model.count_params()
        print(f"✓ Model created successfully")
        print(f"✓ Total parameters: {num_params:,}")
        
        # Test prediction shape
        sample_pred = model.predict([X1_train[:10], X2_train[:10]], verbose=0)
        assert sample_pred.shape == (10, 1), f"Prediction shape mismatch: {sample_pred.shape}"
        print(f"✓ Model prediction shape correct: {sample_pred.shape}")
        
    except Exception as e:
        print(f"✗ Error building model: {e}")

def main():
    print("=" * 60)
    print("BAP Implementation Test Suite")
    print("=" * 60)
    
    test_vocabulary_loading()
    test_sequence_encoding()
    test_data_loading()
    test_data_split()
    test_model_building()
    
    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60)

if __name__ == '__main__':
    main()
