# NeuroTrack - Handoff Package

Project: NeuroTrack, an explainable early-warning and decision-support system for financial distress (BCC351 mini project, ABES Engineering College).
Team: Pranav Mudgal, Priyansh Gupta. Mentor: Mrs Akshita Sharma.

One-line idea: NeuroTrack does not stop at predicting which businesses are in distress. Given a limited rescue budget, it decides which businesses to fund so the most value is recovered.

## What is in this folder

| Folder | Contents |
|---|---|
| 1_presentation | The 9-slide project deck (PDF) |
| 2_model | The working ML pipeline: data generator, model training, SHAP explainability, capital allocation optimizer, plus all generated outputs in `outputs/` |
| 3_prototype_ui | `neurotrack-prototype.html` (early static UI prototype) and `neurotrack_results.html` (results page with embedded charts) |
| 4_docs_and_prompts | Master document, idea notes, and the Antigravity build prompts for the UI. Start with `neurotrack-prototype-prompt-v3_LATEST.md` and `neurotrack-final-antigravity-prompt.md` |
| 99_old_version_incomplete | An earlier pipeline version. Superseded and not runnable on its own (it expects files that were not saved). Ignore unless curious |

## How to run the model

Needs Python 3.10 or newer.

    cd 2_model
    pip install -r requirements.txt
    ./run_all.sh          (on Windows: run the four scripts below in order)

Order: `generate_dataset.py`, `train_models.py`, `explainability.py`, `allocation_optimizer.py`. Each reads and writes the `outputs/` folder, so run them from inside `2_model`.
`NeuroTrack_Pipeline_single_file.py` is an all-in-one version that also builds an HTML report.

This package was re-run end to end before sending and reproduced the numbers below.

## Current results (8,000 synthetic businesses)

- Best model by F1: Logistic Regression (accuracy 0.914, F1 0.889, ROC-AUC 0.975). XGBoost: accuracy 0.908, F1 0.880, ROC-AUC 0.973. KNN and Random Forest are in the same range.
- Allocation demo: with a Rs 150 lakh budget, risk-ranked funding recovers an expected Rs 52.5 lakh and the knapsack optimizer recovers Rs 96.8 lakh (84.4% more) on the same budget.

## Honest status: read this before presenting or building further

1. The data is synthetic. `generate_dataset.py` simulates businesses from a hidden "health" variable. High accuracy here shows the pipeline works, not that it would work on real companies.
2. Recovery probability is an assumed formula in `allocation_optimizer.py` (based on risk score and cash-flow-to-debt), not learned from real recovery outcomes. The 84% uplift depends on that assumption, so present it as a demonstration of the allocation method, not as a measured result.
3. The deck promises things the code does not do yet:
   - Temporal validation (train on past, test on future): the dataset has no time dimension and uses a random split.
   - LightGBM: only XGBoost, Logistic Regression, Random Forest and KNN are implemented.
   - FastAPI, PostgreSQL and a live dashboard connected to the model: not built. The UI files are standalone prototypes.
   - LendingClub or public SME data: not used yet.
4. The deck does not mention the capital allocation layer, which is the main differentiator. It exists only in the code and the docs.

## Suggested next steps

1. Swap in a real public dataset (LendingClub or an SME dataset) and add a real time-based split.
2. Replace the assumed recovery formula with a second model, or state it clearly as an assumption.
3. Add LightGBM so the deck and code agree.
4. Wrap the model in a small FastAPI service and connect the UI (see the Antigravity prompts).
5. Add one slide for the capital allocation layer.
