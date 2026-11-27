# NeuroTrack — Antigravity Build Prompt

Paste this into Google Antigravity as your build brief.

---

## Project Overview

Build **NeuroTrack** — an explainable AI early-warning and decision-support dashboard for financial distress in businesses. The entire product should be designed and communicated around a single metaphor: **this is a Financial Emergency Room, not a prediction dashboard.**

Every business being monitored is a "patient." The system continuously tracks their financial vitals, triages them by severity, diagnoses *why* they're at risk, and prescribes a specific intervention — never just a risk number sitting alone on a screen. The UI must make this metaphor feel real through visual language, not just labels.

Build this as a full-stack app: **React (Vite + TypeScript) frontend, FastAPI backend, mock/seeded data is fine for now** (assume real model predictions arrive via a `/predictions` API shape defined below — build the UI against that contract even if the backend just returns seeded JSON for now).

---

## Core Design Language: "Financial ER"

The UI/UX is the single most important part of this build — treat it as a flagship product, not a student dashboard. Specific requirements:

- **Triage color system**: Every business card/row uses a Red / Amber / Green status system (Critical / Watch / Stable) — never rely on numbers alone to convey severity. Color should be immediate and unmissable, like a hospital status board.
- **Vitals monitor aesthetic**: For an individual business's detail view, render its core financial trends (revenue, cash flow, payment delay) as small animated line charts styled like ICU vital-sign monitors — thin glowing lines, subtle grid, moving left to right. This is the single most important visual signature of the product — get this right.
- **Ward/board overview**: The main dashboard should feel like an ER triage board — a list/grid of all monitored businesses, sorted by urgency, with the Red cases visually pulled to the top and given more visual weight.
- **Diagnosis panel**: When a business is opened, show a clear "diagnosis" section — this is where SHAP-driven explanations live. Frame it as "what's driving this condition" with the top 3-5 contributing factors shown as horizontal bars (positive = worsening, negative = improving), not a raw technical SHAP plot.
- **Prescription panel**: Below diagnosis, a "treatment plan" section — the specific recommended intervention for that business's risk profile (e.g., liquidity bridge, receivables recovery, market diversification), framed as a clear actionable card, not a paragraph of text.
- **Typography & tone**: Clean, clinical, confident — think modern healthcare-tech product (Linear, Notion, or a well-designed hospital SaaS), not a flashy consumer app. Generous whitespace, precise type hierarchy, restrained color (the Red/Amber/Green triage system should be the *only* saturated color against an otherwise neutral, calm palette).
- **Motion**: Subtle, purposeful micro-animations only — a business card easing into place when its status changes, a vitals line animating in, a diagnosis bar filling on load. No gratuitous animation.
- **Dark mode default**, with a light mode toggle — ER/monitoring dashboards read better dark.

---

## Screens to Build

1. **Triage Board (home)** — full list of monitored businesses as cards, color-coded by status, sortable by urgency/reachability, with quick-glance vitals sparkline on each card. A prominent summary strip at top: count of Critical / Watch / Stable cases.
2. **Business Detail (case file)** — vitals monitor charts, diagnosis panel (SHAP factors), prescription panel (recommended intervention), and a status/reachability indicator (how much recovery window is left).
3. **Prioritization view** — a ranked worklist for the advisor: which businesses to act on first today, combining risk + reachability, so it reads like a doctor's rounds list, not a leaderboard.
4. **(Optional if time allows) Trend/history view** — how a business's top diagnosis driver has shifted over past months, so the advisor can see if the "illness" is changing shape.

---

## Data Contract (assume this API shape)

```ts
interface BusinessCase {
  id: string;
  name: string;
  status: "critical" | "watch" | "stable"; // triage color
  riskScore: number; // 0-100
  reachability: number; // 0-100, how recoverable / how open the window still is
  vitals: {
    revenue: number[]; // recent trend, e.g. last 6 months
    cashFlow: number[];
    paymentDelayDays: number[];
  };
  diagnosis: {
    factor: string;
    impact: number; // signed, negative = worsening risk, positive = improving
  }[];
  prescription: {
    interventionType: string; // e.g. "Liquidity Bridge", "Receivables Recovery"
    summary: string;
  };
  lastUpdated: string; // ISO date
}
```

Build the frontend entirely against this contract with realistic seeded mock data (8-12 varied businesses spanning all three statuses) so it's fully demoable without a live model.

---

## Tech & Build Instructions

- React + TypeScript + Vite, Tailwind for styling, Recharts or a lightweight custom SVG approach for the vitals sparklines (prefer custom SVG for the ICU-monitor look — Recharts default styling won't achieve it).
- Component-driven: build a `<TriageCard>`, `<VitalsMonitor>`, `<DiagnosisPanel>`, `<PrescriptionCard>`, `<TriageBoard>` as clearly separated components.
- Fully responsive — this needs to demo well on a laptop screen in a viva room.
- Do not stop to ask for confirmation at each step — scaffold the whole project, build all screens with the mock data contract above, and get it to a fully running, visually polished state before pausing for my review.
- When done, give me the exact local run command and confirm it builds cleanly with no errors.

---

## What "done" looks like

A working, visually striking dashboard where I can open it, immediately understand the ER metaphor without being told, click into any business, and see risk explained in plain diagnostic language with a concrete recommended action — all wrapped in a clinical, confident visual design that would not look out of place as a real fintech product demo.
