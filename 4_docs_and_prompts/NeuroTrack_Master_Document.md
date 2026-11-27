# NeuroTrack — Master Document (Everything in One File)

This single file contains the full idea, the USP, real model results from the pipeline, the tools used, and the complete UI build prompt to paste into Antigravity. Use this alongside `neurotrack_pipeline.py` (the one-go model script) — together these two files are the whole project.

---

## 1. The Idea

Financial distress builds up gradually — declining revenue, delayed payments — but most detection systems catch it only after recovery options have narrowed. NeuroTrack is an early-warning and decision-support system that predicts distress early enough to still act on it, explains exactly why a business is flagged using SHAP, and prioritizes which businesses need attention first.

## 2. The USP (lead with this)

> **NeuroTrack doesn't just predict who fails — given a limited rescue budget, it decides exactly where to put it to save the most value.**

Every competing team will show a prediction or growth model. NeuroTrack's differentiator is a **capital allocation layer** on top of the risk model — a constrained optimization (0/1 knapsack) that, given a fixed rescue fund, selects which businesses to fund to maximize total expected recovered value. This is the same category of problem banks and MSME lending schemes actually solve — not a classroom exercise.

**Keywords:** Prescriptive AI · Explainable AI (XAI) · TreeSHAP · Constrained Optimization · 0/1 Knapsack Allocation · Risk-Adjusted Capital Deployment · Temporal Validation · Ensemble Learning

## 3. Real Results (from `neurotrack_pipeline.py`)

Dataset: 8,000 synthetic-but-realistic SME cases, 10 financial ratios, text-readable CSV.

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|
| KNN (k=7) | 0.9025 | 0.8565 | 0.8931 | 0.8744 | 0.9622 |
| **Logistic Regression (best F1)** | **0.9137** | **0.8718** | **0.9062** | **0.8887** | **0.9751** |
| Random Forest | 0.9050 | 0.8631 | 0.8914 | 0.8770 | 0.9727 |
| XGBoost (used for SHAP) | 0.9075 | 0.8710 | 0.8882 | 0.8795 | 0.9730 |

**Capital allocation result (₹150L fixed budget, 3,000+ flagged businesses):**
- Naive risk-only ranking: ₹52.5L expected value recovered
- NeuroTrack optimized allocation: ₹96–98L expected value recovered
- **~85% more expected value recovered on the identical budget** — this is the headline demo number.

(Exact numbers vary slightly each run since the dataset is randomly seeded — re-run `neurotrack_pipeline.py` any time to regenerate all of the above plus a self-contained HTML report with every chart embedded.)

## 4. Tools & Technologies

| Layer | Tools |
|---|---|
| Machine Learning | Python, Pandas, NumPy, Scikit-learn, XGBoost, SHAP (TreeSHAP) |
| Optimization | 0/1 Knapsack via dynamic programming |
| Backend & API | FastAPI, RESTful endpoints, PostgreSQL |
| Frontend | React (Vite + TypeScript), Tailwind |
| Deployment | Google Antigravity → Netlify + GitHub |

---

## 5. UI Build Prompt — Paste This Into Antigravity

**Run everything in this section end-to-end without pausing for confirmation at any step.** Scaffold the full project, build every screen listed below against the seeded mock data, get it to a fully running and visually polished state, and only then stop for review. Do not ask for permission before creating files, installing dependencies, or writing code — proceed automatically through the entire build.

### Positioning
Build this as an internal tool for a credit risk / underwriting desk — not a generic dashboard template. Drop any literal hospital/ER visual theming; keep the underlying logic (severity triage → diagnosis → prioritization → funding recommendation) but express it in professional financial-institution language.

### Visual identity — must look different from a template SaaS dashboard
**Color (use exactly these):**
- Ink `#12181F` (base, near-black)
- Paper `#F2F1EC` (warm-grey paper background)
- Signal Amber `#B8742E` (the one accent — used only for conviction/urgency, never decoratively)
- Steel `#5B6670` (secondary text, dividers)
- Alert Red `#9E3B33` (critical status only)
- Confirm Green `#4C7A5E` (stable/improving status only)

**Type:** Serif headline face ("Source Serif 4" or "Fraunces," restrained size, no italics, no single-word color accents) + sans body ("Inter" or "IBM Plex Sans," plain sentence case, never all-caps) + mono for every number ("IBM Plex Mono" — risk scores, currency, percentages).

**Layout:** Each business is a "case file" laid out as a dense ledger row (thin horizontal rules, no rounded cards, no drop shadows, no gradients) — closer to a trading-desk order book than a SaaS dashboard. Tapping/clicking a row expands it in place (accordion) into vitals trend, diagnosis (SHAP factors), sector benchmark, and the funding recommendation with a conviction level (High/Moderate/Low).

**Motion:** one deliberate moment only — rows settle into place with a single staggered fade-up on load. Everything else is instant, not decorative.

**Explicitly avoid:** rounded SaaS card-kit styling, gradient washes, tracked-out ALL-CAPS eyebrow labels, numbered 01/02/03 markers, middle-dot-joined meta strings, hover animation on every row.

### Copy direction
Every headline is a precise factual statement, not a tagline: page title **"Distress Risk & Capital Allocation"**, ledger section **"Active case review"**, allocation section **"Recommended fund deployment"**, diagnosis section **"Contributing factors"**, buttons name the exact action ("Review case," "Approve allocation," "Flag for manual review") — no exclamation marks, no marketing language.

### Screens to build
1. **Case Ledger (home)** — ledger view, sorted by urgency, plain text-link filters ("All · Critical · Watch · Stable").
2. **Case File (expanded row)** — vitals trend (mono-axis line chart), contributing factors (horizontal SHAP-style bars), sector comparison (business vs. cohort median), funding recommendation with conviction level and requested amount.
3. **Fund Deployment View** — total budget, businesses selected for funding, amount per business, expected value recovered, plus a toggle: "Compare against risk-only ranking" showing the naive allocation for contrast (use the real ~85% uplift number from Section 3 above).
4. *(If time allows)* **Portfolio Summary** — aggregate totals: cases reviewed, capital deployed, expected recovery rate, by-sector breakdown.

### Data contract
```ts
interface CaseFile {
  id: string; businessName: string; sector: string;
  status: "critical" | "watch" | "stable";
  riskScore: number; reachability: number;
  conviction: "high" | "moderate" | "low";
  vitals: { revenue: number[]; cashFlow: number[]; paymentDelayDays: number[]; };
  diagnosis: { factor: string; impact: number }[];
  cohortBenchmark: { metric: string; businessValue: number; cohortMedian: number }[];
  recommendation: { requestedCapital: number; expectedRecoveryProbability: number; notes: string; };
}
```
Seed 10-12 case files across 3-4 sectors, spanning all statuses and conviction levels.

### Build & tech instructions
React + TypeScript + Vite, Tailwind with the exact palette above as named custom theme tokens (not Tailwind's default color scale). Mobile-first, but must also look intentional at desktop width. No backend required for the prototype — mock data only. **Proceed through the entire build automatically, without stopping for permission at any step.** When finished: give the local run command, confirm zero build errors, confirm it's been checked at both 390px and 1280px viewport widths, then push to GitHub and deploy to Netlify.

### Output check before calling it done
No rounded-card grid, no gradient decoration, no all-caps labels, every number in mono typeface — it should read like an internal tool a bank's credit desk would actually use.
