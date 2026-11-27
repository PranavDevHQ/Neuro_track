# NeuroTrack — Working Prototype Build Prompt (Distinctive UI, Minor Pivots)

Paste this into Antigravity to build a working, demoable prototype. This version drops the literal hospital metaphor for a more professional register, adds two small pivots to the idea itself, and specifies a visual identity that should not resemble a template SaaS dashboard.

---

## What's changing from the last version (the pivots)

**Pivot 1 — Rename the operating metaphor.** Instead of "Financial ER," the product now speaks the language of a **capital desk / recovery ledger** — the vocabulary a credit or workout team at a bank actually uses (cases, exposure, recovery, allocation), not medical language. This reads as more professional to a panel and matches the capital-allocation twist far better than a hospital metaphor does.

**Pivot 2 — Add a single headline number the whole prototype is built around.** The home screen leads with one figure: **total expected value recoverable this cycle** (sum of risk-adjusted recovery across all funded cases, given the current allocation). Everything else on the page supports or explains that one number. This gives the prototype a clear "hero fact" instead of opening on a generic list, and it's the number a real bank stakeholder would actually care about first.

---

## Product Identity Brief

- **Subject:** a capital-allocation and early-warning terminal for a credit/recovery team deciding which distressed businesses to fund and how much.
- **Audience:** credit analysts, portfolio managers, MSME lending officers — people who work in ledgers and terminals daily, not consumer apps.
- **Primary job of the UI:** make one number (expected value recoverable) and one decision (where the budget goes) unmissable, with everything else in clean supporting detail.

---

## Design Direction (do not default to a generic SaaS-card look)

Avoid: warm cream background with a terracotta/clay accent, near-black background with a single neon accent, identical rounded cards with soft drop-shadows on everything, tracked-out ALL-CAPS eyebrow labels, middle-dot separated meta strings, monospace labels used decoratively, arrows appended to every button. None of these belong here — they read as generated-template defaults, and this needs to read like a real institutional tool.

**Color system** (ledger/desk aesthetic, not medical, not neon-SaaS):
- Background: deep ink charcoal `#15140F` (not pure black)
- Surface/card: warm parchment `#F7F2E7` used sparingly, only where content needs to read like a printed statement
- Primary accent: deep ledger green `#1F4D3A` — trust, capital, growth
- Secondary accent: aged brass `#B08D57` — used only for the hero number and key highlighted figures, nowhere else
- Risk-critical: muted brick red `#A5341F` (never a bright alarm red)
- Risk-watch: dulled amber `#B8863A`
- Risk-stable: the same ledger green as the primary accent, at lower saturation

**Typography:**
- Display/headline typeface: a distinctive serif with real editorial character (e.g. Fraunces, Newsreader, or similar — something with personality, not a generic system serif) used for the hero number and section headlines.
- Body/data typeface: a clean, slightly technical grotesk sans (e.g. IBM Plex Sans, Söhne, or similar) for everything else — labels, table data, body copy.
- Do not use all-caps for labels. Use sentence case throughout, including headings.
- Keep body line lengths under 80 characters.

**Layout concept:** asymmetric, ledger-inspired — think a printed financial statement redesigned as a live screen, not a grid of equal cards. The hero number gets disproportionate visual weight at the top (large serif numerals, generous whitespace around it, no card border framing it — let it breathe directly on the background). Supporting sections beneath it are organized as clean tabular/list rows with thin hairline dividers, not boxed cards with shadows.

**Motion:** one deliberate moment only — the hero number counts up from zero on page load (600-900ms, eased), and that's the single orchestrated animation. Everything else responds only to direct interaction (tap/expand), no scroll-triggered fade-ins on every section.

---

## Headline & Copy Direction

Write every heading and label from the analyst's point of view, in plain, confident, professional language — no clever wordplay, no medical metaphor language ("triage," "vitals," "diagnosis" are now retired). Use direct financial vocabulary instead:

- Home hero: *"Expected value recoverable this cycle"* (large number), with a plain one-line subhead stating the total budget it's calculated against.
- Case list section heading: *"Active cases"* (not "Triage Board")
- Individual case detail: *"Case summary"*, *"Key drivers"* (replacing "diagnosis"), *"Recommended action"* (replacing "prescription")
- Allocation section: *"Recovery budget allocation"*
- Comparison toggle: *"Compare: risk-ranked vs. optimized allocation"*

Buttons say exactly what they do ("View case," "Compare allocations") — no arrow glyphs appended, no vague verbs like "Submit" or "Explore."

---

## Screens to Build (working prototype scope)

1. **Overview** — hero number (expected value recoverable), budget context line, and a clean list of active cases below it (status color as a thin left border only, not a filled badge).
2. **Case detail** — key drivers (SHAP factors as a simple horizontal bar list, sentence-case labels), recommended action, and a reachability indicator shown as plain text + a minimal bar, not a gauge widget.
3. **Recovery budget allocation** — the capital-allocation view: a single horizontal ledger bar divided into funded cases, a data table beneath it (case, amount allocated, recovery probability, expected value), and the risk-ranked-vs-optimized comparison toggle.
4. **Case list / filter view** — sortable by urgency, expected value, or reachability; filters as plain text toggles, not pill buttons with icons.

---

## Technical Requirements

- React + TypeScript + Vite, Tailwind for utility spacing only (do not let Tailwind's default component patterns drive the visual choices above — the design tokens win).
- Seed 8-12 mock cases with realistic names and numbers so the hero figure and allocation table feel real, not placeholder-ish.
- Fully responsive, phone-first (this needs to open cleanly on a phone), but should also hold up on a laptop screen for a viva presentation.
- Build to a working, clickable state — every screen above should be reachable and populated with mock data — before pausing for my review.
- Take a screenshot of each screen once built and self-check against this brief: does the hero number actually dominate the opening view, do the colors match the palette above exactly, is there anything that looks like a generic template default (rounded cards with shadows, eyebrow labels, gradient washes)? Fix anything that does before presenting it as done.

---

## Output

Give me the local run command, confirm it builds with zero errors, and confirm each of the four screens is reachable and populated before I review it.
