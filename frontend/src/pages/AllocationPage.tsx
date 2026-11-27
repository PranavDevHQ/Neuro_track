import { FormEvent, useState } from "react";
import { Link } from "react-router-dom";
import { AllocateResponse, runAllocation, submitDecision } from "../api";
import { Layout } from "../components/Layout";

export function AllocationPage() {
  const [budget, setBudget] = useState<string>("150");
  const [result, setResult] = useState<AllocateResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [decision, setDecision] = useState("Approved Optimizer");
  const [reason, setReason] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [savedMessage, setSavedMessage] = useState<string | null>(null);

  const handleRun = async (e: FormEvent) => {
    e.preventDefault();
    const numericBudget = Number(budget);
    if (!Number.isFinite(numericBudget) || numericBudget <= 0) {
      setError("Enter a valid positive budget in lakhs INR.");
      return;
    }
    setError(null);
    setSavedMessage(null);
    setLoading(true);
    try {
      const res = await runAllocation(numericBudget);
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Allocation failed");
    } finally {
      setLoading(false);
    }
  };

  const handleDecision = async (e: FormEvent) => {
    e.preventDefault();
    if (!result) return;
    if (!reason.trim()) {
      setError("Please enter a short reason for your decision.");
      return;
    }
    setError(null);
    setSubmitting(true);
    try {
      const saved = await submitDecision(result.allocation_id, decision, reason.trim());
      setSavedMessage(`Decision #${saved.id} (${saved.decision}) recorded.`);
      setReason("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save decision");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Layout>
      <div className="page-header">
        <h1 className="page-title">Capital Allocation</h1>
        <p className="page-subtitle">
          Compare naive risk-ranked funding against NeuroTrack's 0/1 knapsack optimizer under a fixed rescue budget.
        </p>
      </div>

      <div className="card" style={{ marginBottom: 24 }}>
        <form onSubmit={handleRun} style={{ display: "flex", gap: 14, alignItems: "flex-end", flexWrap: "wrap" }}>
          <div style={{ minWidth: 220 }}>
            <label htmlFor="budget" style={{ display: "block", fontSize: 13, fontWeight: 500, marginBottom: 6 }}>
              Rescue budget (Rs Lakhs)
            </label>
            <input
              id="budget"
              type="number"
              min="1"
              max="5000"
              step="0.5"
              className="input num"
              value={budget}
              onChange={(e) => setBudget(e.target.value)}
            />
          </div>
          <button type="submit" className="btn btn-primary" disabled={loading}>
            {loading ? "Running optimizer..." : "Run Allocation"}
          </button>
        </form>
      </div>

      {error && <div className="error-box">{error}</div>}
      {savedMessage && (
        <div className="banner fade-in" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12, flexWrap: "wrap" }}>
          <span>{savedMessage}</span>
          <Link to="/decisions" className="btn btn-secondary btn-sm">
            View Decision Log
          </Link>
        </div>
      )}

      {!result && !loading && (
        <div className="card empty-state">
          Enter a rescue budget (for example, 150 lakhs) and click Run Allocation to compare strategies.
        </div>
      )}

      {result && (
        <div className="fade-in">
          <div className="banner">
            At <strong className="num">Rs {result.budget_lakhs.toFixed(1)}L</strong> across{" "}
            <strong className="num">{result.n_candidates}</strong> flagged candidates, the 0/1 knapsack optimizer recovers{" "}
            <strong className="num">Rs {result.optimizer.expected_value.toFixed(1)}L</strong> vs{" "}
            <strong className="num">Rs {result.baseline.expected_value.toFixed(1)}L</strong> for naive risk-ranking (
            <strong className="num">+{result.uplift_pct.toFixed(1)}%</strong> expected value).
          </div>

          <div className="grid-2" style={{ marginBottom: 24 }}>
            <div className="card">
              <div style={{ fontSize: 12.5, color: "var(--muted)", marginBottom: 4 }}>Baseline Strategy</div>
              <h2 style={{ fontSize: 17, fontWeight: 600, marginBottom: 14 }}>Naive Risk-Ranked</h2>
              <div style={{ display: "flex", gap: 24, marginBottom: 18, flexWrap: "wrap" }}>
                <div>
                  <div className="stat-label">Businesses funded</div>
                  <div className="stat-value num">{result.baseline.n_funded}</div>
                </div>
                <div>
                  <div className="stat-label">Expected value</div>
                  <div className="stat-value num">Rs {result.baseline.expected_value.toFixed(1)}L</div>
                </div>
                <div>
                  <div className="stat-label">Deployed</div>
                  <div className="stat-value num">Rs {result.baseline.capital_deployed.toFixed(1)}L</div>
                </div>
              </div>

              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Business</th>
                      <th>Sector</th>
                      <th>Capital</th>
                      <th>Exp. Value</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.baseline.businesses.map((b) => (
                      <tr key={b.business_id}>
                        <td className="num">
                          <Link to={`/cases/${b.business_id}`} style={{ textDecoration: "underline" }}>
                            {b.business_id}
                          </Link>
                        </td>
                        <td>{b.sector}</td>
                        <td className="num">Rs {b.requested_capital.toFixed(1)}L</td>
                        <td className="num">Rs {b.expected_value.toFixed(1)}L</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div className="card" style={{ borderColor: "var(--accent)" }}>
              <div style={{ fontSize: 12.5, color: "var(--accent)", fontWeight: 500, marginBottom: 4 }}>
                Recommended Strategy
              </div>
              <h2 style={{ fontSize: 17, fontWeight: 600, marginBottom: 14 }}>NeuroTrack 0/1 Knapsack</h2>
              <div style={{ display: "flex", gap: 24, marginBottom: 18, flexWrap: "wrap" }}>
                <div>
                  <div className="stat-label">Businesses funded</div>
                  <div className="stat-value num">{result.optimizer.n_funded}</div>
                </div>
                <div>
                  <div className="stat-label">Expected value</div>
                  <div className="stat-value num" style={{ color: "var(--accent)" }}>
                    Rs {result.optimizer.expected_value.toFixed(1)}L
                  </div>
                </div>
                <div>
                  <div className="stat-label">Deployed</div>
                  <div className="stat-value num">Rs {result.optimizer.capital_deployed.toFixed(1)}L</div>
                </div>
              </div>

              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Business</th>
                      <th>Sector</th>
                      <th>Capital</th>
                      <th>Exp. Value</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.optimizer.businesses.map((b) => (
                      <tr key={b.business_id}>
                        <td className="num">
                          <Link to={`/cases/${b.business_id}`} style={{ textDecoration: "underline" }}>
                            {b.business_id}
                          </Link>
                        </td>
                        <td>{b.sector}</td>
                        <td className="num">Rs {b.requested_capital.toFixed(1)}L</td>
                        <td className="num">Rs {b.expected_value.toFixed(1)}L</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>

          <div className="card" style={{ marginBottom: 24 }}>
            <h2 style={{ fontSize: 16, fontWeight: 600, marginBottom: 6 }}>Approve or Override</h2>
            <p style={{ fontSize: 13.5, color: "var(--muted)", marginBottom: 16 }}>
              Record your governance decision for Allocation #{result.allocation_id}.
            </p>
            <form onSubmit={handleDecision}>
              <div className="field" style={{ maxWidth: 320 }}>
                <label htmlFor="decision">Decision</label>
                <select
                  id="decision"
                  className="select"
                  value={decision}
                  onChange={(e) => setDecision(e.target.value)}
                >
                  <option value="Approved Optimizer">Approve Optimizer</option>
                  <option value="Overridden with Baseline">Override with Baseline</option>
                  <option value="Deferred">Defer for Committee Review</option>
                </select>
              </div>
              <div className="field">
                <label htmlFor="reason">Reason</label>
                <textarea
                  id="reason"
                  rows={3}
                  className="textarea"
                  placeholder="Document why this allocation plan was approved or overridden..."
                  value={reason}
                  onChange={(e) => setReason(e.target.value)}
                  required
                />
              </div>
              <button type="submit" className="btn btn-primary" disabled={submitting}>
                {submitting ? "Saving..." : "Record Decision"}
              </button>
            </form>
          </div>

          <div className="card">
            <h2 style={{ fontSize: 15, fontWeight: 600, marginBottom: 8 }}>Known Model &amp; Formula Limitations</h2>
            <ul style={{ paddingLeft: 18, color: "var(--muted)", fontSize: 13.5, display: "flex", flexDirection: "column", gap: 6 }}>
              <li>Synthetic dataset generated from a latent health variable with no temporal dimension (random stratified split).</li>
              <li>Recovery probability uses an assumed heuristic formula rather than a model trained on observed recovery outcomes.</li>
              <li>Allocation optimizer uses XGBoost + TreeSHAP (matching <code>2_model/allocation_optimizer.py</code>), while <code>train_models.py</code> selects Logistic Regression by F1.</li>
              <li>Requested capital is rounded to 0.5L increments for 0/1 knapsack dynamic programming.</li>
            </ul>
          </div>
        </div>
      )}
    </Layout>
  );
}
