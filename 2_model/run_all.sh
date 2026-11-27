#!/usr/bin/env bash
# Regenerates dataset, models, SHAP plots and allocation results into ./outputs
set -e
mkdir -p outputs
python3 generate_dataset.py
python3 train_models.py
python3 explainability.py
python3 allocation_optimizer.py
echo "Done. See ./outputs"
