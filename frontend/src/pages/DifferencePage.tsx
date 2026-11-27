import { Layout } from "../components/Layout";

const ROWS = [
  {
    dimension: "Output",
    typical: "Ranked list of distress probabilities per SME",
    neurotrack: "Actionable funded list maximizing expected recovered value",
  },
  {
    dimension: "Budget awareness",
    typical: "None — top-risk firms can exhaust funds with low recovery",
    neurotrack: "0/1 knapsack solver over exact rescue budget (0.5L grid)",
  },
  {
    dimension: "Explanation",
    typical: "Black-box score or global feature weights only",
    neurotrack: "Per-case TreeSHAP drivers showing why risk is high or low",
  },
  {
    dimension: "What-if / counterfactual",
    typical: "Static score with no recourse or sensitivity analysis",
    neurotrack: "Live feature sliders plus Budget Court counterfactuals & error-cost weights",
  },
  {
    dimension: "Time awareness",
    typical: "Single static snapshot",
    neurotrack: "Sentinel quarterly trajectory tracking risk jumps and moved SHAP drivers",
  },
  {
    dimension: "Human decision log",
    typical: "No governance or override tracking",
    neurotrack: "Audit trail capturing model recommendation, human decision, reason, and override rate",
  },
];

export function DifferencePage() {
  return (
    <Layout>
      <div className="page-header">
        <h1 className="page-title">How NeuroTrack Is Different</h1>
        <p className="page-subtitle">
          A typical distress model stops at ranking risk. NeuroTrack decides who to fund under a fixed budget, explains why, and shows what would change the decision.
        </p>
      </div>

      <div className="card">
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Dimension</th>
                <th>Typical Risk Model</th>
                <th style={{ color: "var(--accent)" }}>NeuroTrack</th>
              </tr>
            </thead>
            <tbody>
              {ROWS.map((row) => (
                <tr key={row.dimension}>
                  <td style={{ fontWeight: 600 }}>{row.dimension}</td>
                  <td style={{ color: "var(--muted)" }}>{row.typical}</td>
                  <td style={{ color: "var(--ink)", background: "var(--accent-tint)" }}>{row.neurotrack}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </Layout>
  );
}
