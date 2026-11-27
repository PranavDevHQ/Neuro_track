# NeuroTrack — Master Reference

Everything discussed so far in one place: the idea, the model, the major twist, every supporting twist, the tools, and the full chart spec. Open this on your phone as your single source of truth before the viva.

---

## 1. The Core Idea

Financial distress builds up gradually — declining revenue, delayed payments — but most detection systems catch it only after recovery options have narrowed. NeuroTrack is an early-warning and decision-support system that does three things conventional models don't: predicts distress early enough to still act on it, explains exactly why a business is flagged instead of giving a black-box number, and tells an advisor who to prioritize when multiple businesses are at risk at once.

One-line pitch: *we don't stop at prediction, we treat prediction as the starting point, not the finish line.*

---

## 2. The Model (technical core)

Gradient-boosted decision trees (XGBoost / LightGBM) trained on time-series financial data per business — revenue trends, cash flow, payment history — using engineered trend-based features rather than single-month snapshots, because a trend predicts trouble better than a static number. Temporal validation is used (train on past, test on future) to avoid data leakage. Tree-based models are chosen over deep learning because they outperform on structured tabular data and pair efficiently with SHAP (via TreeSHAP) for explainability.

Pipeline: **Predict → Explain → Prioritize → Recommend.**

---

## 3. The Major Twist — From Prediction to Capital Allocation

95% of competing teams will build a prediction or growth model. The reframe that sets NeuroTrack apart:

> NeuroTrack doesn't predict who will fail — it decides where a limited rescue budget should go to save the most value.

Every analytics tool ends at an *insight*. A real financial decision is about **how much capital, where, on what terms.** NeuroTrack's final layer turns risk + reachability + counterfactual outputs (already built) into a constrained optimization problem: given a fixed rescue fund, which combination of businesses to fund maximizes total expected recovered value — the same math investment banks use for risk-adjusted portfolio construction.

Pitch line: *"Other teams tell you who's going to fail. We tell you — if you only have a limited fund, where to put it to save the most value."*

Why it works: it changes the category entirely (not a prediction model, a decision-making financial instrument), it has an obvious real-world buyer (banks, MSME lending schemes like CGTMSE, VC funds), and it reuses all existing model components — only a lightweight allocation layer is new.

---

## 4. Supporting Twists (already built into the design)

**Overarching narrative — the "Financial ER"**
The whole product is framed as an emergency room for businesses, not a dashboard. Risk model = vitals monitoring, SHAP = diagnosis, prioritization = triage, recommendation = treatment plan. This is the framing device that ties every other twist together and makes the product instantly intuitive to a non-technical panel.

**Reachability Window**
A second axis alongside risk: how much recovery window is still open. High risk + high reachability = act now; high risk + low reachability = already too late. Prevents the model from wasting attention on unsavable cases.

**Counterfactual recommendations**
Beyond "why is this business risky," the model computes "what specific change would reduce the risk score" (e.g. cutting payment delay from 15 to 5 days drops risk from 40% to 22%) — an actionable lever, not just a static feature-importance chart.

**Peer-precedent matching**
Compares a business to similar-profile businesses from the past, showing how many recovered and what intervention they used — grounds recommendations in real precedent (case-based reasoning) rather than a black box.

**Driver drift tracking**
Tracks how a business's *dominant* SHAP factor changes over time (e.g. cash-flow-driven this month, revenue-driven last month) — signals that the type of distress is shifting, not just its severity.

**Triage color-coding**
Every business gets a Red / Amber / Green status instead of a raw percentage — instantly readable, even by a non-technical panel.

**Acute vs. Chronic distinction**
Differentiates sudden-shock distress (e.g. a big client leaving) from slow-decline distress (gradual revenue erosion) based on rate-of-change in the underlying features, since each needs a different kind of intervention.

**Specialist referral routing**
Routes each diagnosed case toward a specific intervention track (e.g. "liquidity specialist" for cash-flow-driven cases vs. "growth specialist" for revenue-decline cases) instead of one-size-fits-all advice.

**Relapse / readmission monitoring**
Businesses marked "recovered" aren't dropped from tracking — they stay on a lighter-touch watch mode, since a business that once went into distress has a higher relapse risk than one that never did.

**Network / contagion effect (stretch twist)**
Models distress as something that can spread through connected businesses (supplier-customer links, shared sector) rather than treating every business as an isolated case — a simplified version can be done via sector-level clustering if relationship data isn't available.

**Confidence-aware predictions (stretch twist)**
Every prediction carries an uncertainty band — the model flags when it's unsure and defers to human judgment instead of forcing a falsely confident number.

**Budget-constrained prioritization**
The mathematical backbone of the major twist above — turns "who to help first" from a simple sort into a constrained optimization (expected value maximized under a fixed capacity/budget), similar in structure to a knapsack problem.

---

## 5. Tools & Technologies

| Layer | Tools |
|---|---|
| Machine Learning | Python, Pandas, NumPy, Scikit-learn, XGBoost, LightGBM, SHAP |
| Backend & API | FastAPI, RESTful endpoints, PostgreSQL for predictions and logs |
| Frontend | React (Vite + TypeScript), Tailwind |
| Datasets | LendingClub or public SME datasets |
| Deployment (UI prototype) | Built via Google Antigravity, hosted free on Netlify |

---

## 6. Full Chart System (what to actually build)

All charts share one mobile-first page, one consistent Red/Amber/Green status color system, and the same seeded mock dataset (8-12 businesses).

1. **Vitals Monitor** — per-business revenue/cash-flow/payment-delay trends as glowing ICU-style line charts, animated draw-in, pulsing last-point dot.
2. **Triage Board** — home screen, stacked cards sorted by urgency, color bar per card, tappable status filter chips.
3. **Diagnosis Panel** — horizontal SHAP factor bars diverging from center (red = worsening, green = improving), tap for plain-English explanation.
4. **Reachability Matrix** — Risk × Reachability scatter plot with labeled quadrants ("Act Now," "Too Late," "Monitor," "Stable").
5. **Prioritization Worklist** — ranked "today's rounds" list combining risk + reachability into one urgency score.
6. **Capital Allocation View** — the major-twist visualization: a segmented budget bar showing which businesses get funded and how much, with expected value recovered, plus a toggle comparing naive risk-ranked allocation vs. the optimized allocation.
7. **Driver Drift Trend** *(optional, time-permitting)* — color-banded timeline showing how a business's dominant risk driver has shifted month to month.

Full detailed build prompt for these seven charts (styling, animation, interaction specs) is in the separate **"NeuroTrack — Full Chart System Prompt"** artifact — use that one directly when building in Antigravity.

---

## 7. One-line summary for quick recall

*NeuroTrack is a Financial ER: it predicts distress early, explains why via SHAP, triages by risk and reachability, and — its core differentiator — decides how to allocate a limited rescue budget across at-risk businesses to save the most value.*
