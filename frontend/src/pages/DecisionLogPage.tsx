import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { DecisionRecord, DecisionSummary, fetchDecisionSummary, fetchDecisions } from "../api";
import { Layout } from "../components/Layout";

export function DecisionLogPage() {
  const [decisions, setDecisions] = useState<DecisionRecord[]>([]);
  const [summary, setSummary] = useState<DecisionSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    Promise.all([fetchDecisions(), fetchDecisionSummary()])
      .then(([data, sum]) => {
        if (active) {
          setDecisions(data);
          setSummary(sum);
          setError(null);
        }
      })
      .catch((err) => {
        if (active) setError(err instanceof Error ? err.message : "Failed to load decision log");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <Layout>
      <div className="page-header" style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 16, flexWrap: "wrap" }}>
        <div>
          <h1 className="page-title">Decision Log</h1>
          <p className="page-subtitle">
            Human-in-the-loop audit trail of model recommendations, approvals, and overrides.
          </p>
        </div>
        <Link to="/allocation" className="btn btn-primary btn-sm">
          New Allocation
        </Link>
      </div>

      {summary && (
        <div className="grid-4" style={{ gridTemplateColumns: "repeat(3, minmax(0, 1fr))" }}>
          <div className="stat-card">
            <div className="stat-label">Total Decisions</div>
            <div className="stat-value num">{summary.total_decisions}</div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Override Rate</div>
            <div className="stat-value num">
              {summary.override_rate_pct.toFixed(1)}% ({summary.override_count}/{summary.total_decisions})
            </div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Top Override Reasons</div>
            <div style={{ fontSize: 13.5, color: "var(--muted)" }}>
              {summary.top_override_reasons.length === 0
                ? "No overrides recorded yet"
                : summary.top_override_reasons.map((r) => `${r.reason} (${r.count})`).join(" · ")}
            </div>
          </div>
        </div>
      )}

      {error && <div className="error-box">{error}</div>}

      <div className="card">
        {loading ? (
          <div className="loading-state">Loading decision history...</div>
        ) : decisions.length === 0 ? (
          <div className="empty-state">
            No decisions recorded yet. Run an allocation first to approve or override a plan.
          </div>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Allocation</th>
                  <th>Recommended</th>
                  <th>Human Decision</th>
                  <th>Reason</th>
                  <th>Budget</th>
                  <th>Optimizer EV</th>
                  <th>Recorded By</th>
                  <th>Timestamp</th>
                </tr>
              </thead>
              <tbody>
                {decisions.map((d) => (
                  <tr key={d.id}>
                    <td className="num">#{d.id}</td>
                    <td className="num">#{d.allocation_id}</td>
                    <td style={{ fontSize: 13, color: "var(--muted)" }}>{d.recommended_action}</td>
                    <td>
                      <span className={`tag ${d.decision.toLowerCase().includes("approve") ? "tag-stable" : "tag-watch"}`}>
                        {d.decision}
                      </span>
                    </td>
                    <td>{d.reason}</td>
                    <td className="num">{d.budget_lakhs != null ? `Rs ${d.budget_lakhs.toFixed(1)}L` : "—"}</td>
                    <td className="num">
                      {d.optimizer_expected_value != null ? `Rs ${d.optimizer_expected_value.toFixed(1)}L` : "—"}
                    </td>
                    <td>{d.decided_by}</td>
                    <td className="num">{new Date(d.created_at).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </Layout>
  );
}
