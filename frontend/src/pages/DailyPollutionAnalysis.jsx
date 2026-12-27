
import { useEffect, useMemo, useState } from "react";
import {
  Activity,
  Database,
  AlertTriangle,
  TrendingUp,
  RefreshCw,
  Filter,
  ChevronLeft,
  ChevronRight,
} from "lucide-react";

import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from "recharts";

import {
  getDailyPollution,
  getDailyPollutionSummary,
  getCities,
} from "../services/api";

import StatCard from "../components/StatCard";

const PAGE_SIZE = 50;

const POLLUTANTS = ["PM2.5", "PM10", "NO2"];

const formatNumber = (value) => {
  if (value === null || value === undefined) return "—";

  return Number(value).toLocaleString("en-IN", {
    maximumFractionDigits: 2,
  });
};

export default function DailyPollutionAnalysis() {
  const [cities, setCities] = useState([]);

  const [observations, setObservations] = useState([]);
  const [summary, setSummary] = useState([]);

  const [selectedCity, setSelectedCity] = useState("All");
  const [selectedPollutant, setSelectedPollutant] = useState("All");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");

  const [offset, setOffset] = useState(0);
  const [totalReturned, setTotalReturned] = useState(0);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [summaryError, setSummaryError] = useState("");

  async function loadData(currentOffset = 0) {
    setLoading(true);
    setError("");
    setSummaryError("");

    const filters = {
      city_name: selectedCity,
      pollutant: selectedPollutant,
      start_date: startDate,
      end_date: endDate,
    };

    try {
      const [dailyResult, summaryResult] = await Promise.all([
        getDailyPollution({
          ...filters,
          limit: PAGE_SIZE,
          offset: currentOffset,
        }),
        getDailyPollutionSummary(filters),
      ]);

      setObservations(dailyResult.results || []);
      setTotalReturned(dailyResult.total_returned || 0);
      setOffset(currentOffset);

      setSummary(summaryResult.summary || []);
    } catch (err) {
      console.error("Daily pollution loading error:", err);
      setError(
        "Unable to load daily pollution data. Please check the backend."
      );
      setObservations([]);
      setTotalReturned(0);
    } finally {
      setLoading(false);
    }
  }

  async function loadCities() {
    try {
      const result = await getCities();
      setCities(Array.isArray(result) ? result : []);
    } catch (err) {
      console.error("City loading error:", err);
    }
  }

  useEffect(() => {
    loadCities();
    loadData(0);
  }, []);

  function applyFilters() {
    if (
      startDate &&
      endDate &&
      new Date(startDate) > new Date(endDate)
    ) {
      setError("Start date cannot be later than end date.");
      return;
    }

    loadData(0);
  }

  function changePage(direction) {
    const nextOffset = offset + direction * PAGE_SIZE;

    if (nextOffset < 0) return;

    loadData(nextOffset);
  }

  const totalObservations = summary.reduce(
    (sum, item) => sum + Number(item.total_observations || 0),
    0
  );

  const aboveReference = summary.reduce(
    (sum, item) => sum + Number(item.above_reference_count || 0),
    0
  );

  const averageConcentrations = summary.filter(
    (item) => item.average_concentration !== null
  );

  const chartData = useMemo(() => {
    return averageConcentrations.map((item) => {
      const limits = {
        "PM2.5": 60,
        PM10: 100,
        NO2: 80,
      };

      return {
        pollutant: item.parameter_name,
        average: Number(item.average_concentration),
        referenceLimit: limits[item.parameter_name],
        unit: item.unit,
      };
    });
  }, [summary]);

  const currentPage = Math.floor(offset / PAGE_SIZE) + 1;
  const hasNextPage = observations.length === PAGE_SIZE;

  return (
    <div>
      <header className="topbar">
        <div>
          <h1>Daily Pollution Analysis</h1>
          <p>
            Explore daily pollutant observations and compare concentrations
            with reference limits.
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

      {/* Summary cards */}
      <div className="stats-grid">
        <StatCard
          title="Total Observations"
          value={
            loading
              ? "..."
              : formatNumber(totalObservations)
          }
          description="Records matching selected filters"
          icon={Database}
          color="blue"
        />

        <StatCard
          title="Above Reference"
          value={
            loading
              ? "..."
              : formatNumber(aboveReference)
          }
          description="Observations above reference limits"
          icon={AlertTriangle}
          color="orange"
        />

        <StatCard
          title="Pollutants Tracked"
          value={loading ? "..." : summary.length}
          description="Available pollutant categories"
          icon={Activity}
          color="purple"
        />

        <StatCard
          title="Average Concentration"
          value={
    loading
      ? "..."
      : Math.max(
          0,
          ...summary.map((item) => Number(item.total_cities || 0))
        )
  }
  description="Cities represented in selected data"
  icon={TrendingUp}
  color="green"
          
          
        />
      </div>

      {/* Filters */}
      <section className="dashboard-card">
        <div className="card-heading">
          <div>
            <h2>Filter Daily Observations</h2>
            <p>Select a city, pollutant and date range.</p>
          </div>
          <Filter size={21} />
        </div>

        <div className="daily-filters">
          <div className="filter-field">
            <label htmlFor="daily-city">City</label>
            <select
              id="daily-city"
              value={selectedCity}
              onChange={(e) => setSelectedCity(e.target.value)}
            >
              <option value="All">All Cities</option>
              {cities.map((city) => (
                <option
                  key={city.city_id ?? city.city_name}
                  value={city.city_name}
                >
                  {city.city_name}
                </option>
              ))}
            </select>
          </div>

          <div className="filter-field">
            <label htmlFor="daily-pollutant">Pollutant</label>
            <select
              id="daily-pollutant"
              value={selectedPollutant}
              onChange={(e) => setSelectedPollutant(e.target.value)}
            >
              <option value="All">All Pollutants</option>
              {POLLUTANTS.map((pollutant) => (
                <option key={pollutant} value={pollutant}>
                  {pollutant}
                </option>
              ))}
            </select>
          </div>

          <div className="filter-field">
            <label htmlFor="daily-start-date">Start Date</label>
            <input
              id="daily-start-date"
              type="date"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
            />
          </div>

          <div className="filter-field">
            <label htmlFor="daily-end-date">End Date</label>
            <input
              id="daily-end-date"
              type="date"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
            />
          </div>

          <button
            className="apply-filter-btn"
            onClick={applyFilters}
            disabled={loading}
          >
            Apply Filters
          </button>
        </div>

        {summaryError && (
          <div className="error-message">{summaryError}</div>
        )}
      </section>

      {/* Average concentration chart */}
      <section className="dashboard-card">
        <div className="card-heading">
          <div>
            <h2>Average Pollutant Concentration</h2>
            <p>
              Average recorded concentration compared with reference limits.
            </p>
          </div>
          <TrendingUp size={22} />
        </div>

        {loading ? (
          <p className="muted-text daily-empty">Loading chart...</p>
        ) : chartData.length > 0 ? (
          <div className="daily-chart">
            <ResponsiveContainer width="100%" height={330}>
              <BarChart
                data={chartData}
                margin={{ top: 15, right: 20, left: 5, bottom: 5 }}
              >
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="pollutant" />
                <YAxis />
                <Tooltip
                  formatter={(value, name, item) => [
                    `${formatNumber(value)} ${item.payload.unit}`,
                    name,
                  ]}
                />
                <Legend />
                <Bar
                  dataKey="average"
                  name="Average concentration"
                  fill="#3b82f6"
                  radius={[5, 5, 0, 0]}
                />
                <Bar
                  dataKey="referenceLimit"
                  name="Reference limit"
                  fill="#f59e0b"
                  radius={[5, 5, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <p className="muted-text daily-empty">
            No summary data available for these filters.
          </p>
        )}

        <p className="daily-note">
          Reference comparisons are indicative only. They are not official
          AQI calculations or NAAQS compliance determinations.
        </p>
      </section>

      {/* Pollutant summary table */}
      <section className="dashboard-card">
        <h2>Pollutant Summary</h2>
        <p className="muted-text">
          Concentration statistics for the selected filters.
        </p>

        <div className="daily-table-wrapper">
          <table className="daily-table">
            <thead>
              <tr>
                <th>Pollutant</th>
                <th>Observations</th>
                <th>Average</th>
                <th>Minimum</th>
                <th>Maximum</th>
                <th>Above Reference</th>
              </tr>
            </thead>

            <tbody>
              {summary.map((item) => (
                <tr key={item.parameter_name}>
                  <td>{item.parameter_name}</td>
                  <td>{formatNumber(item.total_observations)}</td>
                  <td>{formatNumber(item.average_concentration)}</td>
                  <td>{formatNumber(item.minimum_concentration)}</td>
                  <td>{formatNumber(item.maximum_concentration)}</td>
                  <td>
                    <span className="daily-count">
                      {formatNumber(item.above_reference_count)}
                    </span>
                  </td>
                </tr>
              ))}

              {!loading && summary.length === 0 && (
                <tr>
                  <td colSpan="6" className="daily-no-data">
                    No summary records found.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>

      {/* Daily observations */}
      <section className="dashboard-card">
        <div className="card-heading">
          <div>
            <h2>Daily Observation Records</h2>
            <p>
              Showing up to {PAGE_SIZE} records per page.
            </p>
          </div>
          <Database size={21} />
        </div>

        {loading ? (
          <p className="muted-text daily-empty">
            Loading daily observations...
          </p>
        ) : observations.length > 0 ? (
          <>
            <div className="daily-table-wrapper">
              <table className="daily-table">
                <thead>
                  <tr>
                    <th>Date</th>
                    <th>City</th>
                    <th>Station</th>
                    <th>Pollutant</th>
                    <th>Concentration</th>
                    <th>Reference Limit</th>
                    <th>Comparison</th>
                  </tr>
                </thead>

                <tbody>
                  {observations.map((item, index) => (
                    <tr
                      key={`${item.station_id}-${item.parameter_name}-${item.measurement_date}-${index}`}
                    >
                      <td>{item.measurement_date}</td>
                      <td>{item.city_name}</td>
                      <td>{item.station_name}</td>
                      <td>{item.parameter_name}</td>
                      <td>
                        {formatNumber(item.concentration)} {item.unit}
                      </td>
                      <td>
                        {item.reference_limit} {item.unit}
                      </td>
                      <td>
                        <span
                          className={`comparison-badge ${
                            item.comparison === "Above reference limit"
                              ? "above"
                              : "within"
                          }`}
                        >
                          {item.comparison}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="daily-pagination">
              <button
                className="pagination-btn"
                onClick={() => changePage(-1)}
                disabled={offset === 0 || loading}
              >
                <ChevronLeft size={16} />
                Previous
              </button>

              <span>
                Page {currentPage}
              </span>

              <button
                className="pagination-btn"
                onClick={() => changePage(1)}
                disabled={!hasNextPage || loading}
              >
                Next
                <ChevronRight size={16} />
              </button>
            </div>
          </>
        ) : (
          <p className="muted-text daily-empty">
            No daily observations found for the selected filters.
          </p>
        )}
      </section>
    </div>
  );
}
    