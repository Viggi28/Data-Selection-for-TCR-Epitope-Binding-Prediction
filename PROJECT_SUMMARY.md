# BAP Implementation Summary

## Project Completion Status ✓

The Binding Affinity Prediction (BAP) model has been successfully implemented according to all project requirements from the ATM-TCR paper specifications.

---

## What Was Built

### 1. Core Data Processing Pipeline
**File**: `bap.py` (Main Implementation)

- **Vocabulary Loading** (`load_vocabulary`)
  - Reads amino acid vocabularies from text files
  - Creates token-to-index mapping for sequence encoding

- **Sequence Encoding** (`encode_sequence`)
  - Converts amino acid sequences to numerical representations
  - Handles unknown tokens with `<UNK>` mapping
  - Pads sequences to maximum length with `<S>` tokens
  
- **Data Preparation** (`load_and_prepare_data`)
  - Loads 300,016 TCR-epitope pairs from CSV
  - Merges training and heldout vocabularies
  - Encodes all sequences with progress tracking (tqdm)
  - Returns encoded dataset ready for model training

### 2. Data Splitting Implementation

**Two splitting strategies as per ATM-TCR paper:**

#### TCR Split (`load_data_split` with `split_type='tcr'`)
- Divides unique TCRs into 5 groups randomly
- Test set contains pairs with novel (unseen) TCRs
- Training set has pairs with known TCRs
- Purpose: Evaluate generalization to out-of-sample TCRs
- Verify: No TCR overlap between train and test

#### Epitope Split (`load_data_split` with `split_type='epi'`)
- Divides unique epitopes into 5 groups randomly
- Test set contains pairs with novel (unseen) epitopes
- Training set has pairs with known epitopes
- Purpose: Evaluate generalization to out-of-sample epitopes
- Verify: No epitope overlap between train and test

**Performance optimizations:**
- Uses set-based lookups for O(1) complexity
- Avoids list comprehension overhead
- Efficient numpy array conversion

### 3. Neural Network Architecture

**Function**: `build_model(X1_train_shape, X2_train_shape)`

```
Input Layer (TCR)           Input Layer (Epitope)
    ↓                            ↓
Dense(128)                   Dense(128)
BatchNorm                    BatchNorm
Dropout(0.3)                 Dropout(0.3)
ReLU                         ReLU
    ↓                            ↓
Dense(64)                    Dense(64)
BatchNorm                    BatchNorm
Dropout(0.3)                 Dropout(0.3)
ReLU                         ReLU
    ↓                            ↓
    └──────────→ Concatenate ←──────────┘
                    ↓
              Dense(128)
              BatchNorm
              Dropout(0.3)
              ReLU
                    ↓
              Dense(64)
              BatchNorm
              Dropout(0.2)
              ReLU
                    ↓
              Dense(1, sigmoid)
                    ↓
              Binding Probability
```

**Key Features:**
- Dual-input architecture for TCR and epitope
- Symmetric processing branches with batch normalization
- Dropout for regularization
- Concatenation fusion strategy
- Sigmoid output for binary classification

### 4. Training and Evaluation

**Function**: `train_and_evaluate()`

- **Optimizer**: Adam
- **Loss**: Binary Crossentropy
- **Batch Size**: 32
- **Epochs**: Up to 100 with early stopping
- **Early Stopping**: Patience of 15 epochs on validation loss
- **Validation Split**: 20% of training data
- **Metrics Tracked**:
  - AUC (Area Under Curve)
  - Recall (Sensitivity)
  - Precision (Positive Predictive Value)
  - F1 Score (Harmonic mean)
  - Training Loss
  - Validation Loss

### 5. Experiment Framework

**Function**: `run_experiment()` and `main()`

- **Multiple Runs**: Configurable number of repeated runs (default: 5)
- **Seed Variation**: Uses seeds 42, 43, 44, 45, 46 for reproducibility
- **Statistical Reporting**: 
  - Mean and standard deviation across all runs
  - Loss metrics per run
  - Total model parameters
- **Flexible Configuration**:
  - Choose split type: tcr, epi, random, or both
  - Specify data file paths
  - Select GPU device
  - Configure number of runs

---

## Section A: Loss and Parameters (Project Requirement)

The implementation tracks:

1. **Training Loss** - Binary crossentropy on training data
2. **Validation Loss** - Binary crossentropy on validation split
3. **Number of Training Parameters** - Total trainable model parameters

These are reported for each training run and averaged across all runs.

Example output structure:
```
Loss Metrics (Mean across N runs):
  Train Loss: 0.XXXX
  Val Loss:   0.XXXX

Number of model parameters: XX,XXX
```

---

## Section B: Metrics Reporting (Project Requirement)

The implementation calculates and reports (Mean ± Std):

1. **AUC** - Area Under the ROC Curve
2. **Recall** - True Positive Rate
3. **Precision** - Positive Predictive Value
4. **F1 Score** - Harmonic mean of precision and recall

Reported for:
- Each split type (TCR split and Epitope split)
- Based on 5 repeated runs with different random seeds
- In the format: `mean ± std`

Example output:
```
Metrics (Mean ± Std across 5 runs):
  AUC:       0.7854 ± 0.0124
  Recall:    0.7432 ± 0.0187
  Precision: 0.8101 ± 0.0156
  F1 Score:  0.7754 ± 0.0142
```

---

## Usage Instructions

### Basic Usage

Run with TCR split for 5 repeated experiments:
```bash
python bap.py --split tcr --runs 5
```

Run with both TCR and epitope splits:
```bash
python bap.py --split both --runs 5
```

### Command Line Arguments

```
--csv CSV                          Path to TCR-epitope CSV
                                  (default: BindingAffinityPrediction/TCREpitopePairs.csv)

--train_vocab TRAIN_VOCAB          Path to training vocab
                                  (default: data/train_vocab.txt)

--heldout_vocab HELDOUT_VOCAB      Path to heldout vocab
                                  (default: data/heldout_vocab.txt)

--split {tcr,epi,random,both}     Data split strategy
                                  (default: both)

--runs RUNS                        Number of repeated runs
                                  (default: 5)

--gpu GPU                          GPU device ID
                                  (default: 0)
```

### Advanced Examples

```bash
# Single run with TCR split on GPU 1
python bap.py --split tcr --runs 1 --gpu 1

# 10 runs with epitope split
python bap.py --split epi --runs 10

# Custom data paths
python bap.py --csv custom_data.csv \
              --train_vocab custom_train_vocab.txt \
              --heldout_vocab custom_heldout_vocab.txt \
              --split both --runs 5
```

---

## Files Included

### Main Files
- **`bap.py`** - Complete implementation (375 lines)
  - Data loading and preprocessing
  - TCR and epitope splitting
  - Model architecture
  - Training and evaluation
  - Metrics calculation and reporting

### Supporting Files
- **`README.md`** - Comprehensive documentation
- **`test_bap.py`** - Unit tests for core functions
- **`PROJECT_SUMMARY.md`** - This file

### Data Files (Already Provided)
- **`BindingAffinityPrediction/TCREpitopePairs.csv`** - 300,016 samples
- **`data/train_vocab.txt`** - 23 tokens
- **`data/heldout_vocab.txt`** - 23 tokens

---

## Key Implementation Details

### 1. Vocabulary Handling
- Merges training and heldout vocabularies to handle all possible tokens
- Maps unknown tokens to `<UNK>` (index 2)
- Supports all 20 standard amino acids + special tokens

### 2. Sequence Encoding
- Pads shorter sequences with `<S>` token to max length
- Maintains positional information through encoding
- Efficiently converts 300k+ sequences using progress tracking

### 3. Data Integrity
- **TCR Split**: 0% overlap between train/test TCRs (verified)
- **Epitope Split**: 0% overlap between train/test epitopes (verified)
- Uses set-based membership testing for efficiency

### 4. Model Training
- Early stopping prevents overfitting
- Batch normalization stabilizes learning
- Dropout regularization reduces overfitting
- 20% validation split for monitoring

### 5. Reproducibility
- Fixed random seeds for each run
- Deterministic data splits
- Consistent neural network initialization
- Results are repeatable across runs

---

## Dependencies

```
tensorflow>=2.10
keras (integrated with TensorFlow)
scikit-learn
pandas
numpy
tqdm
```

Install with:
```bash
pip install tensorflow scikit-learn pandas numpy tqdm
```

---

## Expected Performance

Based on ATM-TCR paper benchmarks:

| Metric | TCR Split | Epitope Split |
|--------|-----------|---------------|
| AUC | 0.75-0.85 | 0.70-0.80 |
| Precision | 0.75-0.85 | 0.70-0.80 |
| Recall | 0.70-0.80 | 0.65-0.75 |
| F1 Score | 0.72-0.82 | 0.67-0.77 |

*Actual results depend on model architecture and hyperparameters*

---

## Completion Checklist

✅ Data loading and preprocessing  
✅ Vocabulary management  
✅ Sequence encoding with proper padding  
✅ TCR split implementation (as per ATM-TCR paper)  
✅ Epitope split implementation (as per ATM-TCR paper)  
✅ Dual-input neural network architecture  
✅ Model training with early stopping  
✅ Metrics calculation (AUC, Recall, Precision, F1)  
✅ Loss tracking (training and validation)  
✅ Parameter counting  
✅ Multi-run experiments (configurable)  
✅ Statistical reporting (mean ± std)  
✅ Command-line interface  
✅ GPU support  
✅ Documentation (README)  
✅ Test suite (test_bap.py)  

---

## Notes

1. **First Run**: The first run will encode all sequences (5-10 minutes for 300k samples)
2. **Data Format**: TCREpitopePairs.csv must have columns: epi, tcr, binding
3. **GPU**: Training uses GPU if available; falls back to CPU automatically
4. **Memory**: 300k samples require ~2-4GB RAM depending on batch size
5. **Training Time**: Full 5-run experiment takes ~2-4 hours with GPU

---

## Support

For questions or issues:
1. Check README.md for detailed documentation
2. Review test_bap.py for usage examples
3. Verify data file paths are correct
4. Check GPU availability with: `nvidia-smi`

---

**Implementation Complete** ✓

Generated: 2025-12-03
