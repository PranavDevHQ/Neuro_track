# NeuroTrack — Final Prototype Build Prompt (real data, wired UI)

Paste into Antigravity. This builds the case-desk UI (v2 design direction already established) but wired to the **actual computed model output** attached below — not mock data.

---

## What's attached / provided

Three real CSV outputs from a trained pipeline (XGBoost, SHAP, allocation optimizer) — use these as the data source, loaded client-side at build time:

1. `neurotrack_dataset.csv` — full 6,000-business dataset with engineered features and labels
2. `allocation_candidates.csv` — the at-risk subset with predicted_prob, reachability, conviction, requested_capital, recovery_probability, expected_value_recovered
3. `optimized_allocation.csv` — the subset actually selected for funding under the budget-constrained optimizer
4. `model_results.json` — accuracy/precision/recall/F1/ROC-AUC for all four trained models
5. `shap_feature_importance.csv` — global feature importance ranking

Place these in `/src/data/` and load them at build time (papaparse for CSV, direct import for JSON) — no backend needed for the prototype.

---

## Screens (same structure as the v2 design brief, now data-driven)

1. **Case Ledger** — render from `allocation_candidates.csv`, sorted by predicted_prob descending, status derived as: `predicted_prob >= 0.7` → critical, `>= 0.4` → watch, else stable.
2. **Case File (expand row)** — show that business's SHAP-driven top factors (use `shap_feature_importance.csv` ranking applied to that row's own feature values — compute sign/direction from whether the feature is above/below the dataset median), reachability, and recommendation block (requested_capital, recovery_probability, conviction).
3. **Fund Deployment View** — read directly from `optimized_allocation.csv` vs. a naive risk-sort of `allocation_candidates.csv` computed client-side, to reproduce the same naive-vs-optimized comparison, with the real ₹ figures.
4. **Model Performance panel** (new — add this as a small screen/section) — render the model comparison table straight from `model_results.json`: Logistic Regression, KNN, Random Forest, XGBoost, with accuracy/precision/recall/F1/ROC-AUC columns. This is what proves to reviewers the numbers are real, not illustrative.

Keep the exact visual system from the v2 brief: ink/paper/signal-amber palette, Source Serif 4 headlines, IBM Plex Mono for every number, ledger-row layout, no rounded card-kit styling, no gradients, sentence-case labels only.

---

## Build instructions

- React + TypeScript + Vite + Tailwind (custom theme tokens: ink, paper, signal, steel, alert, confirm — as defined in the v2 brief).
- Use papaparse to load the CSVs client-side; compute the naive-vs-optimized comparison and per-case SHAP direction in a small utils file, not hardcoded.
- Mobile-first, verified at 390px and 1280px.
- Scaffold everything and get it fully running before pausing for review — don't stop to ask permission at each step.
- After it's running: initialize a git repo, commit, and prepare it for push to GitHub (I'll provide the remote separately) — don't push automatically, just get it commit-ready.
- Give me the local run command and confirm zero build errors.

## Output check
Before done: the Model Performance panel must show the real F1/accuracy/ROC-AUC numbers pulled from the JSON (not placeholders), and the Fund Deployment view must show the real ₹ expected-value-recovered improvement between naive and optimized allocation.
