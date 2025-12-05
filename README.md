# Binding Affinity Prediction (BAP) Model

A neural network-based approach to predict binding affinity between T-cell receptors (TCRs) and epitopes using sequence encoding and dual-input neural networks.

## Quick Start

**For a quick setup:**

### Windows:
```powershell
.\setup.ps1
python bap.py --split tcr --runs 1  # Quick test
```

### Linux/Mac:
```bash
./setup.sh
python bap.py --split tcr --runs 1  # Quick test
```

See [QUICKSTART.md](QUICKSTART.md) for detailed usage instructions.

## Overview

This implementation follows the ATM-TCR paper methodology for evaluating model performance on novel TCRs and epitopes. The model uses:

- **Sequence Encoding**: Amino acid sequences are encoded using provided vocabulary files
- **Dual-Input Architecture**: Separate processing branches for TCR and epitope sequences
- **Data Splitting Strategies**: Both TCR split and epitope split to prevent data leakage

## Project Structure

```
PROJECT/
├── bap.py                              # Main implementation
├── requirements.txt                    # Python dependencies
├── setup.ps1                           # Windows setup script
├── setup.sh                            # Linux/Mac setup script
├── QUICKSTART.md                       # Quick start guide
├── README.md                           # This file
├── BindingAffinityPrediction/
│   └── TCREpitopePairs.csv            # Dataset with 300,016 TCR-epitope pairs
└── data/
    ├── train_vocab.txt                 # Vocabulary from training data
    └── heldout_vocab.txt               # Vocabulary from held-out data
```

## Data Format

**TCREpitopePairs.csv** contains:
- `epi`: Epitope amino acid sequence
- `tcr`: TCR amino acid sequence  
- `binding`: Label (1 = binding, 0 = non-binding)

**Vocabularies** contain amino acid tokens:
- Special tokens: `<S>` (start), `</S>` (end), `<UNK>` (unknown)
- 20 standard amino acids: A, R, N, D, C, Q, E, G, H, I, L, K, M, F, P, S, T, W, Y, V

## Model Architecture

The model consists of:

1. **Sequence Encoding Layer**
   - Input sequences are padded to maximum length
   - Tokens are mapped to vocabulary indices

2. **TCR Processing Branch**
   - Dense(128) → BatchNorm → Dropout(0.3) → ReLU
   - Dense(64) → BatchNorm → Dropout(0.3) → ReLU

3. **Epitope Processing Branch**
   - Dense(128) → BatchNorm → Dropout(0.3) → ReLU
   - Dense(64) → BatchNorm → Dropout(0.3) → ReLU

4. **Fusion & Classification**
   - Concatenate TCR and epitope embeddings
   - Dense(128) → BatchNorm → Dropout(0.3) → ReLU
   - Dense(64) → BatchNorm → Dropout(0.2) → ReLU
   - Dense(1) → Sigmoid

## Data Split Strategies

### TCR Split
- Unique TCRs are randomly divided into 5 groups
- Testing set contains all pairs from 1 group (novel TCRs)
- Training set contains pairs from remaining 4 groups
- **Purpose**: Evaluate performance on out-of-sample TCRs

### Epitope Split
- Unique epitopes are randomly divided into 5 groups
- Testing set contains all pairs from 1 group (novel epitopes)
- Training set contains pairs from remaining 4 groups
- **Purpose**: Evaluate performance on out-of-sample epitopes

## Usage

### Basic Command

```bash
python bap.py --split tcr --runs 5
```

### Command-Line Arguments

```
--csv CSV                    Path to TCR-epitope pairs CSV file
                            (default: BindingAffinityPrediction/TCREpitopePairs.csv)

--train_vocab TRAIN_VOCAB    Path to training vocabulary file
                            (default: data/train_vocab.txt)

--heldout_vocab HELDOUT_VOCAB  Path to heldout vocabulary file
                              (default: data/heldout_vocab.txt)

--split {tcr,epi,random,both}  Data split strategy
                              (default: both)

--runs RUNS                  Number of repeated runs for statistics
                            (default: 5)

--gpu GPU                    GPU device ID
                            (default: 0)
```

### Example Usage

**Run 5 repeated experiments with TCR split:**
```bash
python bap.py --split tcr --runs 5
```

**Run 5 repeated experiments with both TCR and epitope splits:**
```bash
python bap.py --split both --runs 5
```

**Use specific GPU:**
```bash
python bap.py --split tcr --runs 5 --gpu 0
```

## Output Metrics

For each split strategy and repeated run, the model reports:

### Section A: Loss and Parameters
- **Training Loss**: Binary crossentropy loss on training data
- **Validation Loss**: Binary crossentropy loss on validation set
- **Number of Parameters**: Total trainable parameters in the model

### Section B: Performance Metrics (Mean ± Std across runs)
- **AUC**: Area Under the ROC Curve
- **Recall**: True Positive Rate (sensitivity)
- **Precision**: Positive Predictive Value
- **F1 Score**: Harmonic mean of precision and recall

Example output:
```
============================================================
Results Summary for tcr split
============================================================
Number of model parameters: 12345

Metrics (Mean ± Std across 5 runs):
  AUC:       0.7854 ± 0.0124
  Recall:    0.7432 ± 0.0187
  Precision: 0.8101 ± 0.0156
  F1 Score:  0.7754 ± 0.0142

Loss Metrics (Mean across 5 runs):
  Train Loss: 0.4512
  Val Loss:   0.4687
============================================================
```

## Training Details

- **Optimizer**: Adam
- **Loss Function**: Binary Crossentropy
- **Batch Size**: 32
- **Max Epochs**: 100
- **Early Stopping**: Patience of 15 epochs on validation loss
- **Validation Split**: 20% of training data
- **Random Seeds**: 42-46 (for 5 runs)

## Requirements

- TensorFlow 2.x
- Keras (integrated with TensorFlow)
- scikit-learn
- pandas
- numpy
- tqdm

Install with:
```bash
pip install tensorflow scikit-learn pandas numpy tqdm
```

## Implementation Notes

1. **Sequence Encoding**: Sequences are padded to their maximum length to maintain positional information
2. **Vocabulary Merging**: Both training and heldout vocabularies are merged to handle sequences that may contain rare amino acids
3. **Set-Based Lookup**: TCR and epitope lookups use sets for O(1) complexity instead of list searches
4. **Progress Tracking**: tqdm progress bars show encoding progress for large datasets
5. **Reproducibility**: Fixed random seeds ensure consistent results across runs

## References

The data splitting strategy follows:
- ATM-TCR: Predicting TCR-epitope interaction with deep learning (citation format)
- Paper highlights the importance of proper train-test splitting to avoid overfitting to seen TCRs/epitopes

## License

Part of the Comp Bio Project assignments. See LICENSE file for details.
