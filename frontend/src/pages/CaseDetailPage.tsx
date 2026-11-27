import { useEffect, useMemo, useRef, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  DriverItem,
  ExplainResponse,
  fetchBusinessExplain,
  runWhatIf,
} from "../api";
import { Layout } from "../components/Layout";

interface SliderSpec {
  key: string;
  label: string;
  min: number;
  max: number;
  step: number;
}

const SLIDERS: SliderSpec[] = [
  { key: "cash_flow_to_debt", label: "Cash flow to debt", min: -0.6, max: 1.2, step: 0.01 },
  { key: "current_ratio", label: "Current ratio", min: 0.2, max: 4.0, step: 0.05 },
  { key: "quick_ratio", label: "Quick ratio", min: 0.1, max: 3.5, step: 0.05 },
  { key: "interest_coverage_ratio", label: "Interest coverage", min: -2.0, max: 15.0, step: 0.1 },
  { key: "payment_delay_days", label: "Payment delay (days)", min: 0, max: 90, step: 0.5 },
  { key: "working_capital_to_assets", label: "Working capital / assets", min: -0.4, max: 0.6, step: 0.01 },
  { key: "net_profit_margin", label: "Net profit margin", min: -0.4, max: 0.4, step: 0.01 },
  { key: "return_on_assets", label: "Return on assets", min: -0.3, max: 0.35, step: 0.005 },
  { key: "debt_to_equity", label: "Debt to equity", min: 0.05, max: 5.0, step: 0.05 },
  { key: "revenue_growth_3m", label: "3M revenue growth", min: -0.6, max: 0.6, step: 0.01 },
];

export function CaseDetailPage() {
  const { businessId } = useParams<{ businessId: string }>();
  const [baseline, setBaseline] = useState<ExplainResponse | null>(null);
  const [features, setFeatures] = useState<Record<string, number>>({});
  const [riskScore, setRiskScore] = useState<number>(0);
  const [recoveryProb, setRecoveryProb] = useState<number>(0);
  const [status, setStatus] = useState<"critical" | "watch" | "stable">("watch");
  const [drivers, setDrivers] = useState<DriverItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [simulating, setSimulating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const debounceRef = useRef<number | null>(null);

  useEffect(() => {
    if (!businessId) return;
    let active = true;
    setLoading(true);
    fetchBusinessExplain(businessId)
      .then((data) => {
        if (!active) return;
        setBaseline(data);
        setFeatures(data.features);
        setRiskScore(data.risk_score);
        setRecoveryProb(data.expected_recovery_prob);
        setStatus(data.status);
        setDrivers(data.drivers);
        setError(null);
      })
      .catch((err) => {
        if (active) setError(err instanceof Error ? err.message : "Failed to load case");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [businessId]);

  const maxAbsShap = useMemo(() => {
    const maxVal = drivers.reduce((acc, d) => Math.max(acc, Math.abs(d.value)), 0.1);
    return maxVal;
  }, [drivers]);

  const handleSliderChange = (key: string, val: number) => {
    if (!businessId) return;
    const nextFeatures = { ...features, [key]: val };
    setFeatures(nextFeatures);

    if (debounceRef.current) {
      window.clearTimeout(debounceRef.current);
    }
    debounceRef.current = window.setTimeout(async () => {
      setSimulating(true);
      try {
        const res = await runWhatIf(businessId, nextFeatures);
        setRiskScore(res.risk_score);
        setRecoveryProb(res.expected_recovery_prob);
        setStatus(res.status);
        setDrivers(res.drivers);
      } catch (err) {
        setError(err instanceof Error ? err.message : "What-if simulation failed");
      } finally {
        setSimulating(false);
      }
    }, 140);
  };

  const handleReset = () => {
    if (!baseline) return;
    setFeatures(baseline.features);
    setRiskScore(baseline.risk_score);
    setRecoveryProb(baseline.expected_recovery_prob);
    setStatus(baseline.status);
    setDrivers(baseline.drivers);
  };

  return (
    <Layout>
      <div style={{ marginBottom: 18 }}>
        <Link to="/" className="btn btn-secondary btn-sm">
          Back to Portfolio
        </Link>
      </div>

      {error && <div className="error-box">{error}</div>}

      {loading || !baseline ? (
        <div className="card loading-state">Loading case explanation...</div>
      ) : (
        <div className="fade-in">
          <div className="page-header" style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 16, flexWrap: "wrap" }}>
            <div>
              <h1 className="page-title num">
                {baseline.business_id} &middot; {baseline.sector}
              </h1>
              <p className="page-subtitle">
                Requested rescue capital: <strong className="num">Rs {baseline.requested_capital.toFixed(1)}L</strong>
              </p>
            </div>
            <span className={`tag tag-${status}`} style={{ fontSize: 13, padding: "4px 12px" }}>
              {status}
            </span>
          </div>

          <div className="grid-4" style={{ gridTemplateColumns: "repeat(3, minmax(0, 1fr))" }}>
            <div className="stat-card">
              <div className="stat-label">Distress Risk Score {simulating ? "(updating...)" : ""}</div>
              <div className="stat-value num">{(riskScore * 100).toFixed(1)}%</div>
            </div>
            <div className="stat-card">
              <div className="stat-label">Baseline Risk Score</div>
              <div className="stat-value num">{(baseline.risk_score * 100).toFixed(1)}%</div>
            </div>
            <div className="stat-card">
              <div className="stat-label">Est. Recovery Probability</div>
              <div className="stat-value num">{(recoveryProb * 100).toFixed(1)}%</div>
            </div>
          </div>

          <div className="grid-2">
            <div className="card">
              <h2 style={{ fontSize: 16, fontWeight: 600, marginBottom: 6 }}>SHAP Risk Drivers</h2>
              <p style={{ fontSize: 13, color: "var(--muted)", marginBottom: 20 }}>
                Dark bars push predicted distress risk higher; green bars reduce distress risk.
              </p>

              <div className="shap-list">
                {drivers.map((d) => {
                  const pct = Math.min(50, (Math.abs(d.value) / maxAbsShap) * 48);
                  const isPos = d.value >= 0;
                  const left = isPos ? 50 : 50 - pct;
                  return (
                    <div key={d.feature} className="shap-row">
                      <span className="shap-label" title={`${d.label}: ${d.feature_value}`}>
                        {d.label}
                      </span>
                      <div className="shap-track">
                        <div className="shap-zero" />
                        <div
                          className={`shap-bar ${isPos ? "pos" : "neg"}`}
                          style={{ left: `${left}%`, width: `${pct}%` }}
                        />
                      </div>
                      <span className="shap-val num">
                        {d.value >= 0 ? "+" : ""}
                        {d.value.toFixed(2)}
                      </span>
                    </div>
                  );
                })}
              </div>
            </div>

            <div className="card">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
                <div>
                  <h2 style={{ fontSize: 16, fontWeight: 600 }}>What-If Simulation</h2>
                  <p style={{ fontSize: 13, color: "var(--muted)" }}>
                    Adjust ratios to test how operational improvements change risk.
                  </p>
                </div>
                <button type="button" className="btn btn-secondary btn-sm" onClick={handleReset}>
                  Reset
                </button>
              </div>

              <div className="slider-grid">
                {SLIDERS.map((s) => {
                  const val = features[s.key] ?? 0;
                  return (
                    <div key={s.key} className="slider-item">
                      <div className="slider-head">
                        <span>{s.label}</span>
                        <span className="num">{val.toFixed(s.step < 0.05 ? 3 : 2)}</span>
                      </div>
                      <input
                        type="range"
                        min={s.min}
                        max={s.max}
                        step={s.step}
                        value={val}
                        onChange={(e) => handleSliderChange(s.key, Number(e.target.value))}
                      />
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        </div>
      )}
    </Layout>
  );
}
