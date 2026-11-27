import { FormEvent, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { AllocateResponse, runAllocation } from "../api";
import { Layout } from "../components/Layout";

export function RankVsAllocatePage() {
  const [budget, setBudget] = useState("150");
  const [result, setResult] = useState<AllocateResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const execute = async (value: number) => {
    setError(null);
    setLoading(true);
    try {
      const res = await runAllocation(value);
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Comparison failed");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    execute(150);
  }, []);

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    const numeric = Number(budget);
    if (!Number.isFinite(numeric) || numeric <= 0) {
      setError("Enter a valid positive budget in lakhs INR.");
      return;
    }
    execute(numeric);
  };

  return (
    <Layout>
      <div className="page-header">
        <h1 className="page-title">Rank vs Allocate</h1>
        <p className="page-subtitle">
          Compare top-risk-first funding against the 0/1 knapsack optimizer and inspect which businesses switch places.
        </p>
      </div>

      <div className="card" style={{ marginBottom: 24 }}>
        <form onSubmit={handleSubmit} style={{ display: "flex", gap: 14, alignItems: "flex-end", flexWrap: "wrap" }}>
          <div style={{ minWidth: 220 }}>
            <label htmlFor="rva-budget" style={{ display: "block", fontSize: 13, fontWeight: 500, marginBottom: 6 }}>
              Rescue budget (Rs Lakhs)
            </label>
            <input
              id="rva-budget"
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
            {loading ? "Comparing..." : "Compare Strategies"}
          </button>
        </form>
      </div>

      {error && <div className="error-box">{error}</div>}

      {loading && !result ? (
        <div className="card loading-state">Running Rank vs Allocate comparison...</div>
      ) : result ? (
        <div className="fade-in">
          <div className="grid-2" style={{ marginBottom: 24 }}>
            <div className="card">
              <div style={{ fontSize: 12.5, color: "var(--muted)", marginBottom: 4 }}>Strategy A</div>
              <h2 style={{ fontSize: 17, fontWeight: 600, marginBottom: 14 }}>Top-Risk-First Funding</h2>
              <div style={{ display: "flex", gap: 24, flexWrap: "wrap" }}>
                <div>
                  <div className="stat-label">Expected value</div>
                  <div className="stat-value num">Rs {result.baseline.expected_value.toFixed(1)}L</div>
                </div>
                <div>
                  <div className="stat-label">Funded</div>
                  <div className="stat-value num">{result.baseline.n_funded}</div>
                </div>
                <div>
                  <div className="stat-label">Capital used</div>
                  <div className="stat-value num">Rs {result.baseline.capital_deployed.toFixed(1)}L</div>
                </div>
              </div>
            </div>

            <div className="card" style={{ borderColor: "var(--accent)" }}>
              <div style={{ fontSize: 12.5, color: "var(--accent)", fontWeight: 500, marginBottom: 4 }}>
                Strategy B (+{result.uplift_pct.toFixed(1)}% uplift)
              </div>
              <h2 style={{ fontSize: 17, fontWeight: 600, marginBottom: 14 }}>0/1 Knapsack Optimizer</h2>
              <div style={{ display: "flex", gap: 24, flexWrap: "wrap" }}>
                <div>
                  <div className="stat-label">Expected value</div>
                  <div className="stat-value num" style={{ color: "var(--accent)" }}>
                    Rs {result.optimizer.expected_value.toFixed(1)}L
                  </div>
                </div>
                <div>
                  <div className="stat-label">Funded</div>
                  <div className="stat-value num">{result.optimizer.n_funded}</div>
                </div>
                <div>
                  <div className="stat-label">Capital used</div>
                  <div className="stat-value num">Rs {result.optimizer.capital_deployed.toFixed(1)}L</div>
                </div>
              </div>
            </div>
          </div>

          <div className="grid-2">
            <div className="card">
              <h2 style={{ fontSize: 16, fontWeight: 600, marginBottom: 6 }}>
                Funded by Risk-Ranking, Skipped by Optimizer ({result.skipped_by_optimizer.length})
              </h2>
              <p style={{ fontSize: 13, color: "var(--muted)", marginBottom: 14 }}>
                Businesses that rank highest in distress risk but deliver poor recovery value per rupee.
              </p>
              {result.skipped_by_optimizer.length === 0 ? (
                <div className="empty-state">No businesses skipped at this budget.</div>
              ) : (
                <div className="table-wrap">
                  <table>
                    <thead>
                      <tr>
                        <th>Business</th>
                        <th>Capital</th>
                        <th>Exp. Value</th>
                        <th>Reason</th>
                      </tr>
                    </thead>
                    <tbody>
                      {result.skipped_by_optimizer.map((b) => (
                        <tr key={b.business_id}>
                          <td className="num">
                            <Link to={`/cases/${b.business_id}`} style={{ textDecoration: "underline" }}>
                              {b.business_id}
                            </Link>
                          </td>
                          <td className="num">Rs {b.requested_capital.toFixed(1)}L</td>
                          <td className="num">Rs {b.expected_value.toFixed(1)}L</td>
                          <td style={{ fontSize: 13, color: "var(--muted)" }}>{b.reason}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>

            <div className="card">
              <h2 style={{ fontSize: 16, fontWeight: 600, marginBottom: 6 }}>
                Funded by Optimizer, Missed by Risk-Ranking ({result.picked_by_optimizer.length})
              </h2>
              <p style={{ fontSize: 13, color: "var(--muted)", marginBottom: 14 }}>
                At-risk businesses selected by the knapsack because their recovery efficiency fits the budget.
              </p>
              {result.picked_by_optimizer.length === 0 ? (
                <div className="empty-state">No additional businesses picked at this budget.</div>
              ) : (
                <div className="table-wrap">
                  <table>
                    <thead>
                      <tr>
                        <th>Business</th>
                        <th>Capital</th>
                        <th>Exp. Value</th>
                        <th>Reason</th>
                      </tr>
                    </thead>
                    <tbody>
                      {result.picked_by_optimizer.map((b) => (
                        <tr key={b.business_id}>
                          <td className="num">
                            <Link to={`/cases/${b.business_id}`} style={{ textDecoration: "underline" }}>
                              {b.business_id}
                            </Link>
                          </td>
                          <td className="num">Rs {b.requested_capital.toFixed(1)}L</td>
                          <td className="num">Rs {b.expected_value.toFixed(1)}L</td>
                          <td style={{ fontSize: 13, color: "var(--muted)" }}>{b.reason}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </div>
        </div>
      ) : null}
    </Layout>
  );
}
