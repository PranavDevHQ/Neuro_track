# NeuroTrack — Full Chart System Prompt (Mobile-First)

Paste this into Antigravity (or any coding agent) to generate **every chart used across NeuroTrack** as one cohesive, mobile-optimized page. Goal: a single HTML page you can open on your phone anytime — no login, no backend needed, works fully on seeded mock data.

---

## Build Target

One self-contained, mobile-first web page containing ALL of the following charts, stacked in a scrollable single-column layout (no desktop-only multi-panel grid — every chart must be legible and usable one-handed on a phone screen, min touch target 44px, no hover-only interactions — use tap).

Use React + TypeScript + Tailwind, custom SVG for anything charty (avoid heavy chart libraries that don't scale down well to mobile widths). Dark mode default. Include a sticky top mini-nav with icons to jump between the chart sections (since it'll be a long scroll on phone).

Seed 8-12 mock businesses spanning Critical/Watch/Stable statuses, and reuse the exact same mock dataset across every chart below so the whole page tells one consistent story.

---

## Chart 1 — Vitals Monitor (per business)

**Major details:**
- Three stacked mini line charts per business: Revenue trend, Cash Flow trend, Payment Delay (days) trend — last 6 data points each.
- ICU-monitor visual style: thin glowing line (2px, soft neon glow via SVG filter), dark near-black background, faint horizontal gridlines only, no axis labels cluttering the chart itself (put units in a small caption below).
- Line color reflects that specific vital's own health, not the business's overall status — e.g. revenue trending down = amber/red tint on that line even if overall status is still "watch."

**Minor details:**
- Animate the line drawing in on load (stroke-dashoffset animation), 600-800ms, eased.
- Small pulsing dot at the last data point, like a live monitor.
- Tap the chart to expand into a bigger full-width view with actual axis values.
- Show a tiny delta badge next to each vital ("▼ 12% vs last month").

---

## Chart 2 — Triage Board Overview (home screen)

**Major details:**
- Vertically stacked cards (not a grid — phone width), sorted by urgency (Critical first).
- Left edge of each card is a thick color bar: red / amber / green.
- Each card shows: business name, one-line vitals sparkline (super condensed, single combined trend line), risk score as a number, and status label.
- Sticky summary strip pinned at top: "3 Critical · 5 Watch · 4 Stable" as three tappable filter chips.

**Minor details:**
- Tapping a filter chip filters the list with a smooth height-collapse animation.
- Critical cards get a very subtle slow pulse on the color bar (not the whole card — keep it calm, not alarming).
- Swipe-left on a card reveals a quick action ("View case file") — standard mobile list pattern.

---

## Chart 3 — Diagnosis Panel (SHAP factors, per business)

**Major details:**
- Horizontal bar chart, one bar per contributing factor (top 4-5 only — don't overwhelm on mobile).
- Bars diverge from a center zero-line: bars extending right (red) = worsening risk, bars extending left (green) = improving/protective factor.
- Factor label sits above its bar (not beside it — mobile width is tight), value shown at bar tip.

**Minor details:**
- Bars animate their width in on scroll-into-view (IntersectionObserver trigger), staggered 80ms apart.
- Tap a bar to reveal a one-line plain-English explanation beneath it (e.g. "Payment delays have grown from 8 to 19 days over 3 months").

---

## Chart 4 — Reachability / Recoverability Matrix

**Major details:**
- A 2x2 scatter plot: X-axis = Risk score, Y-axis = Reachability (recovery window still open). Each business is a dot, colored by triage status.
- Quadrant labels in each corner: "Act Now" (high risk, high reachability), "Monitor" (low risk, high reachability), "Too Late / Damage Control" (high risk, low reachability), "Stable" (low risk, low urgency).
- On mobile, this needs bigger dots and generous spacing since scatter plots are hardest to read on small screens — cap at 12 visible dots, tap a dot to open that business's case file.

**Minor details:**
- Dot size scales slightly with how much capital that business is currently requesting/needs (ties into Chart 6 below).
- Subtle background gradient tint per quadrant to reinforce the zones without needing to read the axis labels.

---

## Chart 5 — Prioritization Worklist

**Major details:**
- Not a chart in the traditional sense — a ranked, numbered vertical list ("today's rounds") combining risk + reachability into one composite urgency score, highest first.
- Each row: rank number, business name, one-line reason ("High risk, still reachable — act today"), and a compact horizontal urgency meter bar.

**Minor details:**
- Rank changes (if data refreshes) animate with a reorder transition (FLIP animation), not an instant jump — makes the "living dashboard" feel real.

---

## Chart 6 — Capital Allocation View (the optimization twist)

**Major details:**
- A horizontal stacked/allocated bar showing a fixed total rescue budget (e.g. ₹50L) divided into segments — one segment per business selected for funding, sized proportionally to capital allocated.
- Below the bar, a simple table/list: business name, capital allocated, expected recovery probability, expected value recovered (allocated × probability).
- A summary line at the bottom: total expected value recovered vs. total budget deployed — this is the "ROI of the rescue fund" headline number.

**Minor details:**
- Segments in the allocation bar are tappable — tapping highlights that business's row below and briefly scales the segment up.
- Include a small "why not fully fund the highest-risk case?" toggle that swaps the view to show what allocation would've looked like under pure risk-ranking (naive) vs. the optimized allocation — a simple before/after comparison, since this is your strongest differentiator and deserves its own toggle.

---

## Chart 7 — Driver Drift Trend (optional, include if time allows)

**Major details:**
- For a single selected business, a small multi-line or stacked-area chart showing how the *dominant* SHAP factor has changed month to month (e.g. cash-flow-driven → revenue-driven → payment-delay-driven).
- Use a distinct color per factor type, with the currently-dominant factor highlighted/bolded in the legend.

**Minor details:**
- Render as a simple color-banded timeline strip rather than a full chart if space is tight on mobile — cleaner and still communicates "the type of illness is shifting."

---

## Global Requirements (apply to every chart above)

- Every chart must degrade gracefully to phone width (375-430px) as the primary target — design mobile-first, not desktop-then-shrink.
- Consistent color system across ALL charts: Red = critical/worsening, Amber = watch/neutral, Green = stable/improving. Never reuse these three colors for anything unrelated to status.
- No chart should require horizontal scrolling to read on a phone.
- Load everything on one URL so it can be bookmarked/opened directly on a phone home screen (add a basic web app manifest + apple-touch-icon so it can be "Added to Home Screen" like a real app).
- Keep total page weight light — this needs to load fast on mobile data, not just wifi.

---

## Output

Scaffold the full page with all seven chart sections using the shared mock dataset, get it running with zero build errors, and give me the local run command plus confirmation it renders correctly at a 390px viewport width before pausing for my review.
