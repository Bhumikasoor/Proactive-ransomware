// src/App.js

import React, { useEffect, useState, useMemo } from "react";
import "./App.css";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
  LineChart,
  Line,
  Legend,
} from "recharts";

const API_URL = "/api/threats"; // backend URL

// =============================
// HELPER FUNCTIONS (shared)
// =============================
function levelBadgeClass(lvl) {
  const l = (lvl || "").toLowerCase();
  if (l === "danger") return "badge badge-danger";
  if (l === "suspicious") return "badge badge-warning";
  return "badge badge-safe";
}

function anomalyText(a) {
  return a ? "Anomalous" : "Normal";
}

function formatEntropy(e) {
  return typeof e === "number" ? e.toFixed(3) : "-";
}

function formatScore(s) {
  return typeof s === "number" ? s.toFixed(3) : "-";
}

function formatTime(ts) {
  if (!ts) return "-";
  const d = new Date(ts);
  if (Number.isNaN(d.getTime())) return "-";
  return d.toLocaleTimeString();
}

// =============================
// MAIN APP
// =============================
function App() {
  const [threats, setThreats] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [levelFilter, setLevelFilter] = useState("all");
  const [search, setSearch] = useState("");
  const [autoRefresh, setAutoRefresh] = useState(true);
  const [activeTab, setActiveTab] = useState("live"); // "live" | "timeline" | "quarantine"

  // FETCH THREATS FROM BACKEND
  const fetchThreats = async () => {
    try {
      setLoading(true);
      const res = await fetch(API_URL);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();

      const sorted = [...data].sort((a, b) => {
        if (!a.timestamp || !b.timestamp) return 0;
        return new Date(b.timestamp) - new Date(a.timestamp);
      });

      setThreats(sorted);
      setError("");
    } catch (err) {
      console.error(err);
      setError("Failed to load threats.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchThreats();
  }, []);

  useEffect(() => {
    if (!autoRefresh) return;
    const id = setInterval(fetchThreats, 5000);
    return () => clearInterval(id);
  }, [autoRefresh]);

  // SUMMARY STATS
  const stats = useMemo(() => {
    const total = threats.length;
    let safe = 0,
      suspicious = 0,
      danger = 0,
      anomalies = 0;

    for (const t of threats) {
      const lvl = (t.final_level || t.level || "").toLowerCase();
      if (lvl === "safe") safe++;
      else if (lvl === "suspicious") suspicious++;
      else if (lvl === "danger") danger++;
      if (t.ml_anomaly) anomalies++;
    }

    return { total, safe, suspicious, danger, anomalies };
  }, [threats]);

  // GRAPH DATA
  const riskChartData = [
    { name: "Safe", value: stats.safe },
    { name: "Suspicious", value: stats.suspicious },
    { name: "Danger", value: stats.danger },
  ];

  const entropyChartData = threats.map((t, i) => ({
    name: t.file_name || `File ${i + 1}`,
    entropy: t.entropy || 0,
    aiScore: t.ml_score || 0,
  }));

  // FILTERING + SEARCH (for live table)
  const filteredThreats = useMemo(() => {
    return threats.filter((t) => {
      const lvl = (t.final_level || t.level || "").toLowerCase();
      const matchesLevel =
        levelFilter === "all" ? true : lvl === levelFilter.toLowerCase();

      const text =
        (t.file_name || "") +
        " " +
        (t.file_path || "") +
        " " +
        (t.process || "");
      const matchesSearch = text
        .toLowerCase()
        .includes(search.toLowerCase());

      return matchesLevel && matchesSearch;
    });
  }, [threats, levelFilter, search]);

  // =============================
  // UI
  // =============================
  return (
    <div className="app-root">
      {/* HEADER */}
      <header className="app-header">
        {/* top: badge + controls */}
        <div className="app-header-top">
          <div className="app-badge">
            🔐 Research Prototype • AI-Driven Ransomware Defense
          </div>

          <div className="header-controls">
            <button className="btn" onClick={fetchThreats} disabled={loading}>
              🔄 Refresh
            </button>
            <label className="toggle">
              <input
                type="checkbox"
                checked={autoRefresh}
                onChange={(e) => setAutoRefresh(e.target.checked)}
              />
              <span>Auto-refresh</span>
            </label>
          </div>
        </div>

        {/* centered hero */}
        <div className="app-hero">
          <h1 className="app-title">
            PROACTIVE RANSOMWARE DETECTION & DEFENSE PLATFORM
          </h1>
          <p className="app-subtitle">
            AI-powered entropy analytics • real-time file behaviour monitoring •
            autonomous threat response
          </p>
          <div className="app-hero-tags">
            <span>Entropy Engine</span>
            <span>ML Anomaly Detector</span>
            <span>Quarantine Center</span>
          </div>
        </div>
      </header>

      <main className="app-main">
        {/* NAV TABS */}
        <nav className="nav-tabs">
          <button
            className={
              "nav-tab " + (activeTab === "live" ? "nav-tab-active" : "")
            }
            onClick={() => setActiveTab("live")}
          >
            🔴 Live Monitor
          </button>
          <button
            className={
              "nav-tab " + (activeTab === "timeline" ? "nav-tab-active" : "")
            }
            onClick={() => setActiveTab("timeline")}
          >
            📈 Attack Timeline
          </button>
          <button
            className={
              "nav-tab " + (activeTab === "quarantine" ? "nav-tab-active" : "")
            }
            onClick={() => setActiveTab("quarantine")}
          >
            🧪 Quarantine Center
          </button>
        </nav>

        {/* ERROR / LOADING (shown on all tabs) */}
        {error && <div className="alert alert-error">{error}</div>}
        {loading && <div className="alert alert-info">Loading...</div>}

        {/* LIVE MONITOR TAB */}
        {activeTab === "live" && (
          <>
            {/* Summary cards */}
            <section className="cards-row">
              <SummaryCard
                title="Total Files"
                value={stats.total}
                accent="accent-neutral"
              />
              <SummaryCard
                title="Safe"
                value={stats.safe}
                accent="accent-safe"
              />
              <SummaryCard
                title="Suspicious"
                value={stats.suspicious}
                accent="accent-warning"
              />
              <SummaryCard
                title="Danger"
                value={stats.danger}
                accent="accent-danger"
              />
              <SummaryCard
                title="AI Anomalies"
                value={stats.anomalies}
                accent="accent-anomaly"
              />
            </section>

            {/* Filters */}
            <section className="filters-row">
              <div className="filter-group">
                <label>Risk Filter:</label>
                <select
                  value={levelFilter}
                  onChange={(e) => setLevelFilter(e.target.value)}
                >
                  <option value="all">All</option>
                  <option value="safe">Safe</option>
                  <option value="suspicious">Suspicious</option>
                  <option value="danger">Danger</option>
                </select>
              </div>

              <div className="filter-group search-group">
                <label>Search:</label>
                <input
                  type="text"
                  placeholder="File name / path / process..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                />
              </div>
            </section>

            {/* Charts */}
            <section className="charts-row">
              <div className="chart-card">
                <h2>Risk Level Distribution</h2>
                <div className="chart-wrapper">
                  <ResponsiveContainer width="100%" height={250}>
                    <BarChart data={riskChartData}>
                      <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                      <XAxis dataKey="name" />
                      <YAxis />
                      <Tooltip />
                      <Bar dataKey="value" />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <div className="chart-card">
                <h2>Entropy & AI Score Trend</h2>
                <div className="chart-wrapper">
                  <ResponsiveContainer width="100%" height={250}>
                    <LineChart data={entropyChartData}>
                      <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                      <XAxis dataKey="name" hide />
                      <YAxis />
                      <Tooltip />
                      <Legend />
                      <Line type="monotone" dataKey="entropy" dot={false} />
                      <Line type="monotone" dataKey="aiScore" dot={false} />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </section>

            {/* Table */}
            <section className="table-section">
              <h2>Recent File Activity</h2>

              {filteredThreats.length === 0 ? (
                <p className="empty-text">No records to display.</p>
              ) : (
                <div className="table-wrapper">
                  <table className="threat-table">
                    <thead>
                      <tr>
                        <th>File</th>
                        <th>Entropy</th>
                        <th>Size</th>
                        <th>Rule Level</th>
                        <th>AI Status</th>
                        <th>AI Score</th>
                        <th>Final</th>
                        <th>Time</th>
                      </tr>
                    </thead>
                    <tbody>
                      {filteredThreats.map((t, idx) => (
                        <tr key={idx}>
                          <td>
                            <div className="file-col">
                              <div className="file-name">{t.file_name}</div>
                              <div className="file-path">{t.file_path}</div>
                            </div>
                          </td>
                          <td>{formatEntropy(t.entropy)}</td>
                          <td>{t.size}</td>
                          <td>
                            <span className={levelBadgeClass(t.rule_level)}>
                              {t.rule_level || "safe"}
                            </span>
                          </td>
                          <td>
                            <span
                              className={
                                t.ml_anomaly ? "badge badge-anomaly" : "badge"
                              }
                            >
                              {anomalyText(t.ml_anomaly)}
                            </span>
                          </td>
                          <td>{formatScore(t.ml_score)}</td>
                          <td>
                            <span className={levelBadgeClass(t.final_level)}>
                              {t.final_level || t.level || "safe"}
                            </span>
                          </td>
                          <td>{formatTime(t.timestamp)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </section>
          </>
        )}

        {/* ATTACK TIMELINE TAB */}
        {activeTab === "timeline" && (
          <AttackTimeline threats={threats} />
        )}

        {/* QUARANTINE CENTER TAB */}
        {activeTab === "quarantine" && (
          <QuarantineCenter threats={threats} />
        )}
      </main>
    </div>
  );
}

// =============================
// CHILD COMPONENTS
// =============================
function SummaryCard({ title, value, accent }) {
  return (
    <div className={`card ${accent}`}>
      <div className="card-title">{title}</div>
      <div className="card-value">{value}</div>
    </div>
  );
}

function AttackTimeline({ threats }) {
  const events = (threats || []).filter((t) => t.timestamp);

  if (events.length === 0) {
    return (
      <section className="table-section">
        <h2>Attack Timeline</h2>
        <p className="empty-text">No events recorded yet.</p>
      </section>
    );
  }

  const sorted = [...events].sort(
    (a, b) => new Date(b.timestamp) - new Date(a.timestamp)
  );

  return (
    <section className="table-section">
      <h2>Attack Timeline</h2>
      <div className="timeline">
        {sorted.map((t, idx) => (
          <div className="timeline-item" key={idx}>
            <div className="timeline-dot" />
            <div className="timeline-content">
              <div className="timeline-header">
                <span className={levelBadgeClass(t.final_level || t.level)}>
                  {(t.final_level || t.level || "safe").toLowerCase()}
                </span>
                <span className="timeline-time">
                  {t.timestamp
                    ? new Date(t.timestamp).toLocaleString()
                    : "-"}
                </span>
              </div>
              <div className="timeline-summary">
                {t.file_name} • entropy {formatEntropy(t.entropy)} • AI{" "}
                {anomalyText(t.ml_anomaly)}
              </div>
              <div className="timeline-meta">
                <span className="timeline-path">{t.file_path}</span>
                {t.quarantined && (
                  <span>
                    Quarantined →{" "}
                    {t.quarantine_path || "(default quarantine folder)"}
                  </span>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}

function QuarantineCenter({ threats }) {
  const quarantined = (threats || []).filter((t) => t.quarantined);

  return (
    <section className="table-section">
      <h2>Quarantine Center</h2>

      {quarantined.length === 0 ? (
        <p className="empty-text">
          No files are currently quarantined. System is stable.
        </p>
      ) : (
        <>
          <p className="quarantine-note">
            These files have been isolated by the engine based on entropy +
            anomaly score. Actions below are illustrative for this prototype.
          </p>
          <div className="table-wrapper">
            <table className="threat-table">
              <thead>
                <tr>
                  <th>File</th>
                  <th>Original Path</th>
                  <th>Quarantine Path</th>
                  <th>Entropy</th>
                  <th>AI Score</th>
                  <th>Final Level</th>
                  <th>Time</th>
                </tr>
              </thead>
              <tbody>
                {quarantined.map((t, idx) => (
                  <tr key={idx}>
                    <td>{t.file_name}</td>
                    <td className="file-path">{t.file_path}</td>
                    <td className="file-path">
                      {t.quarantine_path || "-"}
                    </td>
                    <td>{formatEntropy(t.entropy)}</td>
                    <td>{formatScore(t.ml_score)}</td>
                    <td>
                      <span className={levelBadgeClass(t.final_level)}>
                        {t.final_level || t.level || "danger"}
                      </span>
                    </td>
                    <td>{formatTime(t.timestamp)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="quarantine-actions">
            <button className="btn btn-secondary" disabled>
              ⏪ Simulate Restore (Demo)
            </button>
            <button className="btn btn-danger" disabled>
              🗑️ Simulate Delete (Demo)
            </button>
            <span className="quarantine-note">
              * In this project version, restore/delete actions are shown
              for UI demonstration only.
            </span>
          </div>
        </>
      )}
    </section>
  );
}

export default App;

