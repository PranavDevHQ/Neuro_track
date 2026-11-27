# NeuroTrack: Working Prototype Build Prompt (v3)

Paste this into Antigravity to build a working, demoable prototype. v2 keeps the capital-desk identity and distinctive UI from v1, and adds two interactive features that make the core idea provable in a live demo: a **budget slider** and a **value gap** figure.

---

## The idea in one line

NeuroTrack does not stop at predicting which businesses will fail. It decides where a limited rescue budget should go so the most value is recovered.

## What is new in v2

**Budget slider.** One slider on the overview lets the viewer change the total recovery budget (default Rs 50 lakh, range Rs 20 lakh to Rs 100 lakh). As it moves, the allocation bar, allocation table, and hero number all recompute live, so a panel can see which cases get funded or dropped as money gets tighter.

**Value gap.** Next to the allocation, show one plain sentence with one number: "Optimized allocation recovers Rs X lakh more than funding by risk rank alone." This is the single proof point of the whole project, so it gets prominent placement and updates live with the slider.

---

## What is new in v3

**Stress test.** A small panel on the overview with three scenario toggles: sector demand down 15%, interest rates up 2 points, and a major customer loss across the portfolio. Each toggle shifts every case's risk score, reachability, and recovery probability by a defined amount (set per case in the mock data, since sectors differ), then recomputes the allocation. Show the hero number's change from baseline next to the toggle, for example "down Rs 6.2 lakh from baseline". Only one scenario is active at a time, and a plain "Reset to baseline" control clears it.

**Advisor override log.** On the allocation screen, an advisor can change the amount allocated to any case, or drop or add a case. Every override requires a one-line reason before it saves. Keep a log below the table (case, model recommendation, advisor decision, reason) and show one summary line: "Advisor overrides changed expected value by Rs X lakh versus the model recommendation." This turns the human-decides principle into a working feature.

**Case note.** On each case detail screen, a "Generate case note" button that opens a printable half-page note: case name, key drivers, recommended action, allocated amount, recovery probability, expected value, and any override with its reason. Use the parchment statement surface for it and a print stylesheet so it prints or saves to PDF cleanly.

---

## Product Identity Brief

- **Subject:** a capital-allocation and early-warning terminal for a credit or recovery team deciding which distressed businesses to fund, and how much.
- **Audience:** credit analysts, portfolio managers, MSME lending officers. People who work in ledgers and terminals, not consumer apps.
- **Primary job of the UI:** make one number (expected value recoverable) and one decision (where the budget goes) unmissable, with everything else as clean supporting detail.

---

## Design Direction (avoid the generic SaaS look)

Avoid: warm cream background with terracotta accent, near-black background with one neon accent, identical rounded cards with soft shadows on everything, tracked-out all-caps eyebrow labels, middle-dot separated meta strings, decorative monospace labels, arrows appended to buttons, gradient washes.

**Color system**
- Background: deep ink charcoal `#15140F`
- Statement surface: warm parchment `#F7F2E7`, used sparingly where content should read like a printed statement
- Primary accent: ledger green `#1F4D3A`
- Highlight: aged brass `#B08D57`, only for the hero number and the value gap figure
- Critical: muted brick red `#A5341F`
- Watch: dulled amber `#B8863A`
- Stable: ledger green at lower saturation

**Typography**
- Headlines and hero numerals: a serif with real editorial character (Fraunces or Newsreader).
- Body and data: a clean technical grotesk (IBM Plex Sans or similar).
- Sentence case everywhere. No all-caps labels. Body line length under 80 characters.

**Layout:** asymmetric and ledger-inspired, like a printed financial statement turned into a live screen. The hero number sits directly on the background with no card around it and generous whitespace. Supporting sections are tabular rows with hairline dividers, not boxed cards.

**Motion:** the hero number counts up on first load (600 to 900 ms, eased). The slider's recompute should animate numbers smoothly to their new values and slide allocation bar segments, since that answers the viewer's own action. No scroll-triggered fade-ins.

---

## Copy Direction

Plain, confident, analyst-facing language. No medical metaphor, no wordplay.

- Hero label: "Expected value recoverable this cycle", with a one-line subhead stating the current budget.
- Section headings: "Active cases", "Case summary", "Key drivers", "Recommended action", "Recovery budget allocation".
- Slider label: "Recovery budget".
- Value gap sentence: "Optimized allocation recovers Rs X lakh more than funding by risk rank alone."
- Buttons say what they do: "View case", "Compare allocations". No arrow glyphs.

---

## Screens

1. **Overview.** Hero number, budget slider directly beneath it, value gap sentence, then the list of active cases. Status shows as a thin colored left border only.
2. **Case detail.** Key drivers as a horizontal bar list with sentence-case labels, recommended action, and a reachability indicator as plain text plus a minimal bar. Tapping a driver reveals one plain-English line explaining it.
3. **Recovery budget allocation.** A single horizontal ledger bar split into funded cases, a table beneath it (case, amount allocated, recovery probability, expected value), and a toggle to compare optimized allocation against risk-ranked allocation. Both views respond to the slider.
4. **Case list.** Sortable by urgency, expected value, or reachability. Filters are plain text toggles.
5. **Stress test panel.** Lives on the overview beneath the value gap. Scenario toggles in plain text, baseline comparison figure, reset control.
6. **Override log.** Lives on the allocation screen beneath the table. Entries are tabular rows with hairline dividers, newest first.

---

## Allocation Logic (implement client-side so the slider is instant)

Each seeded case has: `riskScore`, `reachability`, `capitalNeeded` (Rs lakh), and `recoveryProbabilityIfFunded`. Expected value if funded = `capitalNeeded * recoveryProbabilityIfFunded * recoveryMultiplier`.

- **Optimized allocation:** pick the set of cases that maximizes total expected value under the budget (a knapsack-style selection; with 8 to 12 cases a simple dynamic programming or exhaustive search runs instantly).
- **Risk-ranked allocation:** sort cases by risk score descending and fund in order until the budget runs out.
- **Value gap** = optimized total expected value minus risk-ranked total expected value.

Seed the mock data so the two methods genuinely differ at the default budget: at least one highest-risk case should have low reachability and high capital need, so risk-ranking wastes money on it while optimization skips it. The gap should be visibly positive across most of the slider's range.

---

## Scenario and Override Logic

- Each case carries three scenario sensitivities (demand shock, rate shock, customer-loss shock) as multipliers on risk score, reachability, and recovery probability. Mock them so different cases react differently: for example a retail case is hit hard by the demand shock, a highly leveraged case by the rate shock.
- Applying a scenario recomputes both the optimized and risk-ranked allocations, so the value gap also updates under stress.
- Overrides are applied on top of the optimized allocation. The summary line compares the total expected value of the overridden allocation against the untouched optimized one, and it may be negative, in which case say so plainly.
- Keep scenario state and the override log in React state. No backend needed.

---

## Technical Requirements

- React, TypeScript, Vite. Tailwind for spacing utilities only; the design tokens above drive the visuals.
- 8 to 12 mock cases with realistic business names and figures.
- Phone-first and responsive, but it must also hold up on a laptop screen for a viva presentation. The slider must be comfortable to use by thumb.
- No backend required. Mock data and allocation logic live in the frontend.
- Build to a working, clickable state with all six screens and panels reachable and populated before pausing for review.
- Screenshot each screen once built and check it against this brief: does the hero number dominate, do the colors match exactly, does dragging the slider update the hero number, allocation bar, table, and value gap together, and is there anything that looks like a generic template default? Fix whatever does before calling it done.

---

## Output

Give me the local run command, confirm it builds with zero errors, and confirm that every screen works, that the slider and each stress scenario update every figure live, that an override with a reason saves to the log, and that the case note prints cleanly.
