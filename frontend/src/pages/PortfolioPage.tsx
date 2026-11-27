import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { BusinessSummary, fetchBusinesses } from "../api";
import { Layout } from "../components/Layout";

type SortKey = "business_id" | "sector" | "requested_capital" | "risk_score" | "expected_recovery_prob";

const PAGE_SIZE = 50;
const SECTORS = ["all", "Manufacturing", "Retail", "Logistics", "Textiles", "F&B", "Construction"];

export function PortfolioPage() {
  const navigate = useNavigate();
  const [businesses, setBusinesses] = useState<BusinessSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [search, setSearch] = useState("");
  const [sector, setSector] = useState("all");
  const [statusFilter, setStatusFilter] = useState("all");
  const [sortBy, setSortBy] = useState<SortKey>("risk_score");
  const [sortDir, setSortDir] = useState<"asc" | "desc">("desc");
  const [page, setPage] = useState(1);

  useEffect(() => {
    let active = true;
    setLoading(true);
    fetchBusinesses({ limit: 1500 })
      .then((data) => {
        if (active) {
          setBusinesses(data);
          setError(null);
        }
      })
      .catch((err) => {
        if (active) setError(err instanceof Error ? err.message : "Failed to load portfolio");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase();
    const list = businesses.filter((b) => {
      if (sector !== "all" && b.sector !== sector) return false;
      if (statusFilter !== "all" && b.status !== statusFilter) return false;
      if (q && !b.business_id.toLowerCase().includes(q) && !b.sector.toLowerCase().includes(q)) {
        return false;
      }
      return true;
    });

    list.sort((a, b) => {
      const valA = a[sortBy];
      const valB = b[sortBy];
      if (typeof valA === "string" && typeof valB === "string") {
        return sortDir === "asc" ? valA.localeCompare(valB) : valB.localeCompare(valA);
      }
      const numA = Number(valA);
      const numB = Number(valB);
      return sortDir === "asc" ? numA - numB : numB - numA;
    });
    return list;
  }, [businesses, search, sector, statusFilter, sortBy, sortDir]);

  const totalPages = Math.max(1, Math.ceil(filtered.length / PAGE_SIZE));
  const currentPage = Math.min(page, totalPages);
  const pageRows = filtered.slice((currentPage - 1) * PAGE_SIZE, currentPage * PAGE_SIZE);

  const counts = useMemo(() => {
    let critical = 0;
    let watch = 0;
    let candidates = 0;
    for (const b of businesses) {
      if (b.status === "critical") critical += 1;
      else if (b.status === "watch") watch += 1;
      if (b.risk_score > 0.5) candidates += 1;
    }
    return { total: businesses.length, critical, watch, candidates };
  }, [businesses]);

  const toggleSort = (key: SortKey) => {
    if (sortBy === key) {
      setSortDir((d) => (d === "asc" ? "desc" : "asc"));
    } else {
      setSortBy(key);
      setSortDir(key === "business_id" || key === "sector" ? "asc" : "desc");
    }
    setPage(1);
  };

  const sortIndicator = (key: SortKey) => {
    if (sortBy !== key) return "";
    return sortDir === "asc" ? " (asc)" : " (desc)";
  };

  return (
    <Layout>
      <div className="page-header">
        <h1 className="page-title">SME Distress Portfolio</h1>
        <p className="page-subtitle">
          Select a business to inspect its SHAP risk drivers and run what-if simulations, or proceed to Capital Allocation.
        </p>
      </div>

      <div className="grid-4">
        <div className="stat-card">
          <div className="stat-label">Loaded SMEs</div>
          <div className="stat-value num">{counts.total}</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Critical (risk &ge; 0.70)</div>
          <div className="stat-value num">{counts.critical}</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Watch (0.40 &ndash; 0.69)</div>
          <div className="stat-value num">{counts.watch}</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Allocation candidates (&gt; 0.50)</div>
          <div className="stat-value num">{counts.candidates}</div>
        </div>
      </div>

      <div className="card">
        <div className="toolbar">
          <input
            type="search"
            className="input"
            placeholder="Search ID or sector..."
            value={search}
            onChange={(e) => {
              setSearch(e.target.value);
              setPage(1);
            }}
          />

          <select
            className="select"
            value={sector}
            onChange={(e) => {
              setSector(e.target.value);
              setPage(1);
            }}
            aria-label="Filter by sector"
          >
            {SECTORS.map((s) => (
              <option key={s} value={s}>
                {s === "all" ? "All sectors" : s}
              </option>
            ))}
          </select>

          <select
            className="select"
            value={statusFilter}
            onChange={(e) => {
              setStatusFilter(e.target.value);
              setPage(1);
            }}
            aria-label="Filter by status"
          >
            <option value="all">All statuses</option>
            <option value="critical">Critical</option>
            <option value="watch">Watch</option>
            <option value="stable">Stable</option>
          </select>
        </div>

        {error && <div className="error-box">{error}</div>}

        {loading ? (
          <div className="loading-state">Loading portfolio...</div>
        ) : pageRows.length === 0 ? (
          <div className="empty-state">No businesses match the selected filters.</div>
        ) : (
          <>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th className="sortable" onClick={() => toggleSort("business_id")}>
                      Business ID{sortIndicator("business_id")}
                    </th>
                    <th className="sortable" onClick={() => toggleSort("sector")}>
                      Sector{sortIndicator("sector")}
                    </th>
                    <th className="sortable" onClick={() => toggleSort("requested_capital")}>
                      Requested (Rs L){sortIndicator("requested_capital")}
                    </th>
                    <th className="sortable" onClick={() => toggleSort("risk_score")}>
                      Risk Score{sortIndicator("risk_score")}
                    </th>
                    <th className="sortable" onClick={() => toggleSort("expected_recovery_prob")}>
                      Est. Recovery{sortIndicator("expected_recovery_prob")}
                    </th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {pageRows.map((row) => (
                    <tr
                      key={row.business_id}
                      className="clickable"
                      onClick={() => navigate(`/cases/${row.business_id}`)}
                    >
                      <td className="num" style={{ fontWeight: 500 }}>
                        {row.business_id}
                      </td>
                      <td>{row.sector}</td>
                      <td className="num">{row.requested_capital.toFixed(1)}</td>
                      <td className="num">{(row.risk_score * 100).toFixed(1)}%</td>
                      <td className="num">{(row.expected_recovery_prob * 100).toFixed(1)}%</td>
                      <td>
                        <span className={`tag tag-${row.status}`}>{row.status}</span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="pagination">
              <span className="num">
                Showing {(currentPage - 1) * PAGE_SIZE + 1}&ndash;
                {Math.min(currentPage * PAGE_SIZE, filtered.length)} of {filtered.length}
              </span>
              <div style={{ display: "flex", gap: 8 }}>
                <button
                  type="button"
                  className="btn btn-secondary btn-sm"
                  disabled={currentPage <= 1}
                  onClick={() => setPage((p) => Math.max(1, p - 1))}
                >
                  Previous
                </button>
                <button
                  type="button"
                  className="btn btn-secondary btn-sm"
                  disabled={currentPage >= totalPages}
                  onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                >
                  Next
                </button>
              </div>
            </div>
          </>
        )}
      </div>
    </Layout>
  );
}
