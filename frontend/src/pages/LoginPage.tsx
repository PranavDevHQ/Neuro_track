import { FormEvent, useState } from "react";
import { useNavigate } from "react-router-dom";
import { login, setAuth } from "../api";

export function LoginPage() {
  const navigate = useNavigate();
  const [email, setEmail] = useState("analyst@neurotrack.demo");
  const [password, setPassword] = useState("neurotrack-demo");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const res = await login(email, password);
      setAuth(res.access_token, res.user);
      navigate("/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Sign in failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-wrap fade-in">
      <div className="login-center">
        <div className="login-card">
          <div className="brand" style={{ marginBottom: 16 }}>
            <span className="brand-dot" />
            <span>NeuroTrack</span>
          </div>
          <h1 className="page-title" style={{ fontSize: 20 }}>
            Sign in
          </h1>
          <p className="page-subtitle" style={{ marginBottom: 22 }}>
            SME financial distress triage and rescue capital allocation.
          </p>

          {error && <div className="error-box">{error}</div>}

          <form onSubmit={handleSubmit}>
            <div className="field">
              <label htmlFor="email">Email</label>
              <input
                id="email"
                type="email"
                className="input"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                autoComplete="username"
              />
            </div>

            <div className="field">
              <label htmlFor="password">Password</label>
              <input
                id="password"
                type="password"
                className="input"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                autoComplete="current-password"
              />
            </div>

            <button
              type="submit"
              className="btn btn-primary"
              style={{ width: "100%", marginTop: 6 }}
              disabled={loading}
            >
              {loading ? "Signing in..." : "Sign in"}
            </button>
          </form>

          <div className="demo-hint">
            Demo account: <strong>analyst@neurotrack.demo</strong> / <strong>neurotrack-demo</strong>
          </div>
        </div>
      </div>

      <footer className="footer">
        Demo on synthetic data. Recovery probability is an assumed formula, not a measured outcome.
      </footer>
    </div>
  );
}
