
import { useEffect, useState } from "react";
import {
  Database,
  AlertTriangle,
  Copy,
  TrendingUp,
  RefreshCw,
  ChevronLeft,
  ChevronRight,
  ShieldCheck,
} from "lucide-react";

import StatCard from "../components/StatCard";

import {
  getDataQualitySummary,
  getDataQualityIssues,
} from "../services/api";

const PAGE_SIZE = 50;

const numberFormat = (value) =>
  Number(value ?? 0).toLocaleString("en-IN");

const issueLabels = {
  missing: "Missing Value",
  negative: "Negative Value",
  duplicate: "Duplicate",
  outlier: "Statistical Outlier",
};

export default function DataQuality() {
  const [summary, setSummary] = useState(null);
  const [issues, setIssues] = useState([]);
  const [issueType, setIssueType] = useState("all");
  const [offset, setOffset] = useState(0);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadData(nextOffset = 0, selectedType = issueType) {
    setLoading(true);
    setError("");

    try {
      const [summaryResult, issueResult] = await Promise.all([
        getDataQualitySummary(),
        getDataQualityIssues({
          issue_type: selectedType,
          limit: PAGE_SIZE,
          offset: nextOffset,
        }),
      ]);

      setSummary(summaryResult);
      setIssues(issueResult.results || []);
      setOffset(nextOffset);
    } catch (err) {
      console.error("Data quality loading error:", err);
      setError("Unable to load data quality information.");
      setIssues([]);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadData(0, "all");
  }, []);

  function handleFilterChange(value) {
    setIssueType(value);
    loadData(0, value);
  }

  function changePage(direction) {
    const nextOffset = offset + direction * PAGE_SIZE;

    if (nextOffset < 0) return;

    loadData(nextOffset);
  }

  const totalRecords = Number(summary?.total_records || 0);
  const missing = Number(summary?.missing_values || 0);
  const negative = Number(summary?.negative_values || 0);
  const duplicates = Number(summary?.duplicate_records || 0);
  const outliers = Number(summary?.outlier_records || 0);

  const issueCount = missing + negative + duplicates + outliers;

  const currentPage = Math.floor(offset / PAGE_SIZE) + 1;

  const hasNextPage = issues.length === PAGE_SIZE;

  return (
    <div>
      <header className="topbar">
        <div>
          <h1>Data Quality Analysis</h1>
          <p>
            Identify missing, negative, duplicate and unusual
            pollutant measurements.
          </p>
        </div>

        <button
          className="refresh-btn"
          onClick={() => loadData(0)}
          disabled={loading}
        >
          <RefreshCw size={16} />
          Refresh Data
        </button>
      </header>

      {error && <div className="error-message">{error}</div>}

      <div className="stats-grid">
        <StatCard
          title="Total Records"
          value={loading ? "..." : numberFormat(totalRecords)}
          description="Records checked"
          icon={Database}
          color="blue"
        />

        <StatCard
          title="Missing Values"
          value={loading ? "..." : numberFormat(missing)}
          description="Measurements without values"
          icon={AlertTriangle}
          color="orange"
        />

        <StatCard
          title="Negative Values"
          value={loading ? "..." : numberFormat(negative)}
          description="Negative concentrations"
          icon={TrendingUp}
          color="purple"
        />

        <StatCard
          title="Duplicate Records"
          value={loading ? "..." : numberFormat(duplicates)}
          description="Extra records in duplicate groups"
          icon={Copy}
          color="green"
        />
      </div>

      <section className="dashboard-card">
        <div className="card-heading">
          <div>
            <h2>Data Quality Overview</h2>
            <p>Statistical checks across your measurements.</p>
          </div>
          <ShieldCheck size={22} />
        </div>

        <div className="quality-overview-grid">
          <div className="quality-metric">
            <span>Potential outliers</span>
            <strong>{loading ? "..." : numberFormat(outliers)}</strong>
          </div>

          <div className="quality-metric">
            <span>Non-missing, non-negative records</span>
            <strong>
              {loading
                ? "..."
                : numberFormat(
                    summary?.non_missing_nonnegative_records
                  )}
            </strong>
          </div>

          <div className="quality-metric">
            <span>Flagged issue counts*</span>
            <strong>{loading ? "..." : numberFormat(issueCount)}</strong>
          </div>
        </div>

        <p className="quality-note">
          *Issue counts are category counts, not necessarily unique
          records. A record may be included in more than one category
          in the summary.
        </p>
      </section>

      <section className="dashboard-card">
        <div className="card-heading">
          <div>
            <h2>Investigate Data Issues</h2>
            <p>Filter and inspect suspicious observations.</p>
          </div>
          <AlertTriangle size={22} />
        </div>

        <div className="quality-filter">
          <div className="filter-field">
            <label htmlFor="quality-type">Issue Type</label>

            <select
              id="quality-type"
              value={issueType}
              onChange={(e) => handleFilterChange(e.target.value)}
              disabled={loading}
            >
              <option value="all">All Issues</option>
              <option value="missing">Missing Values</option>
              <option value="negative">Negative Values</option>
              <option value="duplicate">Duplicate Records</option>
              <option value="outlier">Statistical Outliers</option>
            </select>
          </div>
        </div>

        <div className="quality-table-wrapper">
          <table className="quality-table">
            <thead>
              <tr>
                <th>Date</th>
                <th>City</th>
                <th>Station</th>
                <th>Pollutant</th>
                <th>Value</th>
                <th>Issue</th>
              </tr>
            </thead>

            <tbody>
              {issues.map((item, index) => (
                <tr
                  key={`${item.station_id}-${item.parameter_name}-${item.collected_at}-${index}`}
                >
                  <td>
                    {item.collected_at
                      ? item.collected_at.slice(0, 10)
                      : "—"}
                  </td>

                  <td>{item.city_name || "—"}</td>
                  <td>{item.station_name || item.station_id || "—"}</td>
                  <td>{item.parameter_name || "—"}</td>

                  <td>
                    {item.value === null
                      ? "Missing"
                      : `${numberFormat(item.value)} ${item.unit || ""}`}
                  </td>

                  <td>
                    <span
                      className={`quality-badge ${item.issue_type}`}
                    >
                      {issueLabels[item.issue_type] || item.issue_type}
                    </span>
                  </td>
                </tr>
              ))}

              {!loading && issues.length === 0 && (
                <tr>
                  <td colSpan="6" className="quality-empty">
                    No matching issues found on this page.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        {loading && (
          <p className="muted-text quality-loading">
            Checking database records...
          </p>
        )}

        <div className="quality-pagination">
          <button
            className="pagination-btn"
            onClick={() => changePage(-1)}
            disabled={offset === 0 || loading}
          >
            <ChevronLeft size={16} />
            Previous
          </button>

          <span>Page {currentPage}</span>

          <button
            className="pagination-btn"
            onClick={() => changePage(1)}
            disabled={!hasNextPage || loading}
          >
            Next
            <ChevronRight size={16} />
          </button>
        </div>
      </section>

      <section className="dashboard-card">
        <h2>How issues are identified</h2>

        <ul className="quality-explanation">
          <li>
            <strong>Missing:</strong> Measurement value is NULL.
          </li>
          <li>
            <strong>Negative:</strong> Concentration is below zero.
          </li>
          <li>
            <strong>Duplicate:</strong> Same station, pollutant and
            collection timestamp occurs more than once.
          </li>
          <li>
            <strong>Outlier:</strong> Value falls outside 1.5 × IQR
            from the pollutant's first and third quartiles.
          </li>
        </ul>

        <p className="quality-note">
          Outliers are statistical flags, not proof of incorrect data.
          Original database records are never modified by this analysis.
        </p>
      </section>
    </div>
  );
}
