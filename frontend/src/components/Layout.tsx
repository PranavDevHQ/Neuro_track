import { ReactNode } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import { clearAuth, getStoredUser } from "../api";

interface LayoutProps {
  children: ReactNode;
}

export function Layout({ children }: LayoutProps) {
  const navigate = useNavigate();
  const user = getStoredUser();

  const handleLogout = () => {
    clearAuth();
    navigate("/login");
  };

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="topbar-inner">
          <NavLink to="/" className="brand">
            <span className="brand-dot" />
            <span>NeuroTrack</span>
          </NavLink>

          <nav className="nav-links" aria-label="Primary navigation">
            <NavLink
              to="/"
              end
              className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
            >
              Portfolio
            </NavLink>
            <NavLink
              to="/rank-vs-allocate"
              className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
            >
              Rank vs Allocate
            </NavLink>
            <NavLink
              to="/allocation"
              className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
            >
              Allocation
            </NavLink>
            <NavLink
              to="/decisions"
              className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
            >
              Decision Log
            </NavLink>
            <NavLink
              to="/difference"
              className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
            >
              How It Differs
            </NavLink>
          </nav>

          <div className="user-bar">
            {user && <span>{user.email}</span>}
            <button type="button" className="btn btn-secondary btn-sm" onClick={handleLogout}>
              Sign out
            </button>
          </div>
        </div>
      </header>

      <main className="main-container fade-in">{children}</main>

      <footer className="footer">
        Demo on synthetic data. Recovery probability is an assumed formula, not a measured outcome.
      </footer>
    </div>
  );
}
