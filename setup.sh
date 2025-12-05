#!/bin/bash

# TCR-Epitope Binding Prediction - Setup Script
# This script creates a virtual environment and installs all dependencies

echo "============================================================"
echo "TCR-Epitope Binding Prediction Setup"
echo "============================================================"
echo ""

# Check if Python is installed
echo "Checking Python installation..."
python3 --version
if [ $? -ne 0 ]; then
    echo "ERROR: Python3 is not installed or not in PATH"
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
    echo "Virtual environment created."
else
    echo "Virtual environment already exists."
fi

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate
echo "Virtual environment activated."

# Upgrade pip
echo "Upgrading pip..."
python -m pip install --upgrade pip
echo "pip upgraded."

# Install requirements
echo "Installing dependencies from requirements.txt..."
pip install -r requirements.txt
if [ $? -eq 0 ]; then
    echo "Dependencies installed successfully."
else
    echo "ERROR: Failed to install dependencies"
    exit 1
fi

echo ""
echo "============================================================"
echo "Setup Complete!"
echo "============================================================"
echo ""
echo "To run the experiment:"
echo "  python bap.py --split tcr --runs 1      # Quick test (TCR split, 1 run)"
echo "  python bap.py --split epitope --runs 1  # Quick test (Epitope split, 1 run)"
echo "  python bap.py --split both --runs 5     # Full experiment (both splits, 5 runs)"
echo ""
