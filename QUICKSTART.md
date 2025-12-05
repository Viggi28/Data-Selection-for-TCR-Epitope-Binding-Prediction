# Quick Start Guide

## Setup (One-time)

### On Windows:
```powershell
.\setup.ps1
```

### On Linux/Mac:
```bash
chmod +x setup.sh
./setup.sh
```

### Manual Setup:
```bash
python3 -m venv .venv
# Windows: .venv\Scripts\Activate.ps1
# Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
```

## Running Experiments

### Quick Test (2-5 minutes)
Test the pipeline with a single run on TCR split:
```bash
python bap.py --split tcr --runs 1
```

### Full Experiment (40-50 minutes on GPU)
Run all 5 folds × 5 runs across both splits (50 models total):
```bash
python bap.py --split both --runs 5
```

### Specific Split Tests
- TCR split only: `python bap.py --split tcr --runs 5`
- Epitope split only: `python bap.py --split epitope --runs 5`

## Command-Line Arguments

- `--split`: Choose data splitting strategy
  - `tcr` - TCR split (divide unique TCRs into 5 groups)
  - `epitope` - Epitope split (divide unique epitopes into 5 groups)
  - `both` - Run both splits sequentially (default)
  
- `--runs`: Number of independent training runs (default: 5)
  - Each run trains on all 5 folds
  - Results aggregated across all runs

## Expected Output

When you run the script, you'll see:

```
============================================================
Running experiment with tcr split
============================================================

Vocabulary size: 23
Loaded 300016 TCR-epitope pairs
Max TCR length: 36, Max epitope length: 43
Encoding TCR sequences...
Encoding epitope sequences...

==================================================
Data Split Info:
Number of overlapping TCRs: 0
Number of overlapping epitopes: 20000+
Training set size: 240000+
Testing set size: 60000+
==================================================

Training model (Run 1) on tcr split...

...training progress...

============================================================
Results Summary for tcr split
============================================================
Number of model parameters: XXXXX

Metrics (Mean ± Std across 1 runs):
  AUC:       0.XXXX ± 0.XXXX
  Recall:    0.XXXX ± 0.XXXX
  Precision: 0.XXXX ± 0.XXXX
  F1 Score:  0.XXXX ± 0.XXXX

Loss Metrics (Mean across 1 runs):
  Train Loss: 0.XXXX
  Val Loss:   0.XXXX
============================================================
```

## What Each Component Does

| Component | Purpose |
|-----------|---------|
| **bap.py** | Main model implementation |
| **README.md** | Complete documentation |
| **test_bap.py** | Verification tests |
| **PROJECT_SUMMARY.md** | Implementation details |
| **TCREpitopePairs.csv** | Training/test data (300k samples) |
| **train_vocab.txt** | Amino acid vocabulary |
| **heldout_vocab.txt** | Additional vocabulary tokens |

## Key Metrics Explained

- **AUC**: How well the model ranks positive vs negative samples (0.5 = random, 1.0 = perfect)
- **Recall**: Of all actual bindings, how many did we find? (Higher = fewer missed)
- **Precision**: Of our predicted bindings, how many were correct? (Higher = fewer false alarms)
- **F1 Score**: Balance between recall and precision

## Troubleshooting

**Q: "ModuleNotFoundError: No module named 'tensorflow'"**
A: Run `pip install tensorflow` to install dependencies

**Q: Encoding takes a long time**
A: This is normal for 300k samples. First run takes 5-10 minutes, then data is cached.

**Q: CUDA/GPU errors**
A: Model automatically falls back to CPU. To use GPU: ensure NVIDIA drivers are installed

**Q: Memory errors**
A: Reduce batch size or use GPU for faster processing

**Q: Different results on each run**
A: Expected! Script uses random seeds (42, 43, 44, etc.) for reproducibility across different machines, but may vary slightly due to floating-point differences.

## Output Files

The script creates console output but does NOT save files by default. To save results:

```python
# Add to bap.py if needed:
with open('results.txt', 'w') as f:
    f.write(f"TCR Split Results: AUC={auc}\n")
```

## Common Commands

```bash
# Check if Python works
python --version

# List installed packages
pip list

# Run quick test
python test_bap.py

# Run with custom GPU
python bap.py --split tcr --runs 5 --gpu 1

# Run both splits with 10 runs
python bap.py --split both --runs 10
```

## Next Steps

1. **Verify installation**: `python test_bap.py`
2. **Run quick test**: `python bap.py --split tcr --runs 1`
3. **Run full experiment**: `python bap.py --split both --runs 5`
4. **Review results**: Check console output for metrics

## Additional Info

- See **README.md** for detailed architecture and methodology
- See **PROJECT_SUMMARY.md** for implementation checklist
- All code is in **bap.py** (375 lines, well-documented)

---

**Ready to run!** Execute any command above to start training the model.
