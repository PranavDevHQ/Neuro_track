import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { DecisionRecord, fetchDecisions } from "../api";
import { Layout } from "../components/Layout";

export function DecisionLogPage() {
  const [decisions, setDecisions] = useState<DecisionRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    fetchDecisions()
      .then((data) => {
        if (active) {
          setDecisions(data);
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
            Audit trail of approved and overridden capital allocation runs.
          </p>
        </div>
        <Link to="/allocation" className="btn btn-primary btn-sm">
          New Allocation
        </Link>
      </div>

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
                  <th>Decision</th>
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
                    <td>
                      <span className="tag tag-stable">{d.decision}</span>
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
