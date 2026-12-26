import { useEffect, useMemo, useState } from "react";
import {
  TrendingUp,
  Database,
  CalendarDays,
  RefreshCw,
  Filter,
} from "lucide-react";
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from "recharts";

import {
  getHistoricalSummary,
  getHistoricalTrends,
  getMonthlyTrends,
  getCities,
  getPollutants,
} from "../services/api";

import StatCard from "../components/StatCard";

const formatNumber = (value) =>
  Number(value).toLocaleString("en-IN", {
    maximumFractionDigits: 2,
  });

const getWeightedAverage = (rows) => {
  const validRows = rows.filter(
    (row) =>
      row.avg_value !== null &&
      row.avg_value !== undefined &&
      Number.isFinite(Number(row.avg_value))
  );

  const totalRecords = validRows.reduce(
    (sum, row) => sum + Number(row.total_records || 0),
    0
  );

  if (!totalRecords) return null;

  const weightedTotal = validRows.reduce(
    (sum, row) =>
      sum +
      Number(row.avg_value) * Number(row.total_records || 0),
    0
  );

  return Number((weightedTotal / totalRecords).toFixed(2));
};

export default function HistoricalTrends() {
  const [summary, setSummary] = useState(null);
  const [cities, setCities] = useState([]);
  const [pollutants, setPollutants] = useState([]);
  const [yearlyTrends, setYearlyTrends] = useState([]);
  const [monthlyTrends, setMonthlyTrends] = useState([]);

  const [selectedCity, setSelectedCity] = useState("All");
  const [selectedPollutant, setSelectedPollutant] = useState("");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");

  const [loading, setLoading] = useState(true);
  const [chartLoading, setChartLoading] = useState(false);
  const [error, setError] = useState("");
  const [chartError, setChartError] = useState("");

  async function loadInitialData() {
    setLoading(true);
    setError("");

    try {
      const [
        summaryData,
        cityData,
        pollutantData,
        yearlyData,
      ] = await Promise.all([
        getHistoricalSummary(),
        getCities(),
        getPollutants(),
        getHistoricalTrends(),
      ]);

      setSummary(summaryData);
      setCities(Array.isArray(cityData) ? cityData : []);
      setPollutants(
        Array.isArray(pollutantData) ? pollutantData : []
      );
      setYearlyTrends(
        Array.isArray(yearlyData) ? yearlyData : []
      );

      const firstPollutant = Array.isArray(pollutantData)
        ? pollutantData[0]?.parameter_name || ""
        : "";

      setSelectedPollutant((current) => current || firstPollutant);

      await loadMonthlyData({
        city_name: "All",
        pollutant: firstPollutant,
      });
    } catch (err) {
      console.error("Historical data error:", err);
      setError("Unable to load historical data. Please check the backend.");
    } finally {
      setLoading(false);
    }
  }

  async function loadMonthlyData(filters = {}) {
    setChartLoading(true);
    setChartError("");

    try {
      const result = await getMonthlyTrends(filters);
      setMonthlyTrends(Array.isArray(result) ? result : []);
    } catch (err) {
      console.error("Monthly trends error:", err);
      setMonthlyTrends([]);
      setChartError(
        "Unable to load monthly trends for the selected filters."
      );
    } finally {
      setChartLoading(false);
    }
  }

  async function applyFilters() {
    if (
      startDate &&
      endDate &&
      new Date(startDate) > new Date(endDate)
    ) {
      setChartError("Start date cannot be later than end date.");
      return;
    }

    await loadMonthlyData({
      city_name: selectedCity === "All" ? "" : selectedCity,
      pollutant: selectedPollutant,
      start_date: startDate,
      end_date: endDate,
    });
  }

  useEffect(() => {
    loadInitialData();
  }, []);

  // Prepare year-wise chart data.
  const yearlyChartData = useMemo(() => {
    const filtered = yearlyTrends.filter((row) => {
      const cityMatches =
        selectedCity === "All" || row.city_name === selectedCity;

      const pollutantMatches =
        !selectedPollutant ||
        row.parameter_name === selectedPollutant;

      return cityMatches && pollutantMatches;
    });

    const grouped = {};

    filtered.forEach((row) => {
      const year = row.year;

      if (!grouped[year]) {
        grouped[year] = [];
      }

      grouped[year].push(row);
    });

    return Object.entries(grouped)
      .map(([year, rows]) => ({
        year,
        average: getWeightedAverage(rows),
      }))
      .filter((row) => row.average !== null)
      .sort((a, b) => Number(a.year) - Number(b.year));
  }, [yearlyTrends, selectedCity, selectedPollutant]);

  // Prepare monthly chart data.
  const monthlyChartData = useMemo(() => {
    const grouped = {};

    monthlyTrends.forEach((row) => {
      // The selected pollutant is kept separate because
      // different pollutants should not be averaged together.
      if (
        selectedPollutant &&
        row.parameter_name !== selectedPollutant
      ) {
        return;
      }

      const monthKey = String(row.month).slice(0, 7);

      if (!grouped[monthKey]) {
        grouped[monthKey] = [];
      }

      grouped[monthKey].push(row);
    });

    return Object.entries(grouped)
      .map(([month, rows]) => ({
        month,
        average: getWeightedAverage(rows),
      }))
      .filter((row) => row.average !== null)
      .sort((a, b) => a.month.localeCompare(b.month));
  }, [monthlyTrends, selectedPollutant]);

  const selectedUnit =
    pollutants.find(
      (item) => item.parameter_name === selectedPollutant
    )?.unit || "";

  return (
    <div>
      <header className="topbar">
        <div>
          <h1>Historical Trends</h1>
          <p>
            Explore historical air-quality patterns across cities and pollutants.
          </p>
        </div>

        <button
          className="refresh-btn"
          onClick={loadInitialData}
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
          title="Total Records"
          value={
            loading
              ? "..."
              : summary?.total_records?.toLocaleString("en-IN") ?? "—"
          }
          description="Historical observations"
          icon={Database}
          color="blue"
        />

        <StatCard
          title="Monitoring Stations"
          value={loading ? "..." : summary?.total_stations ?? "—"}
          description="Historical station coverage"
          icon={TrendingUp}
          color="green"
        />

        <StatCard
          title="Pollutants"
          value={loading ? "..." : summary?.total_pollutants ?? "—"}
          description="Tracked categories"
          icon={CalendarDays}
          color="purple"
        />

        <StatCard
          title="Overall Average"
          value={
            loading
              ? "..."
              : summary?.overall_average !== null &&
                  summary?.overall_average !== undefined
                ? formatNumber(summary.overall_average)
                : "—"
          }
          description="Historical average"
          icon={TrendingUp}
          color="orange"
        />
      </div>

      {/* Historical coverage */}
      <section className="dashboard-card">
        <div className="card-heading">
          <div>
            <h2>Historical Data Coverage</h2>
            <p>Available monitoring period</p>
          </div>
          <CalendarDays size={22} />
        </div>

        <div className="historical-info">
          <div>
            <span>First Recorded Date</span>
            <strong>
              {summary?.first_date?.slice(0, 10) || "—"}
            </strong>
          </div>

          <div>
            <span>Latest Recorded Date</span>
            <strong>
              {summary?.last_date?.slice(0, 10) || "—"}
            </strong>
          </div>
        </div>
      </section>

      {/* Filters */}
      <section className="dashboard-card">
        <div className="card-heading">
          <div>
            <h2>Historical Data Filters</h2>
            <p>Choose a city, pollutant and date range.</p>
          </div>
          <Filter size={21} />
        </div>

        <div className="historical-filters">
          <div className="filter-field">
            <label htmlFor="historical-city">City</label>
            <select
              id="historical-city"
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
            <label htmlFor="historical-pollutant">Pollutant</label>
            <select
              id="historical-pollutant"
              value={selectedPollutant}
              onChange={(e) => setSelectedPollutant(e.target.value)}
            >
              {pollutants.map((pollutant) => (
                <option
                  key={pollutant.pollutant_id ?? pollutant.parameter_name}
                  value={pollutant.parameter_name}
                >
                  {pollutant.parameter_name}
                </option>
              ))}
            </select>
          </div>

          <div className="filter-field">
            <label htmlFor="historical-start-date">Start Date</label>
            <input
              id="historical-start-date"
              type="date"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
            />
          </div>

          <div className="filter-field">
            <label htmlFor="historical-end-date">End Date</label>
            <input
              id="historical-end-date"
              type="date"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
            />
          </div>

          <button
            className="apply-filter-btn"
            onClick={applyFilters}
            disabled={chartLoading || loading}
          >
            {chartLoading ? "Loading..." : "Apply Filters"}
          </button>
        </div>

        {chartError && (
          <div className="error-message">{chartError}</div>
        )}
      </section>

      {/* Yearly trends */}
      <section className="dashboard-card">
        <div className="card-heading">
          <div>
            <h2>Year-wise Pollution Trends</h2>
            <p>
              Historical average of {selectedPollutant || "selected pollutant"}
              {selectedCity !== "All" ? ` in ${selectedCity}` : " across all cities"}.
            </p>
          </div>
          <TrendingUp size={22} />
        </div>

        {yearlyChartData.length > 0 ? (
          <div className="historical-chart">
            <ResponsiveContainer width="100%" height={330}>
              <LineChart
                data={yearlyChartData}
                margin={{ top: 15, right: 20, left: 5, bottom: 5 }}
              >
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="year" />
                <YAxis />
                <Tooltip
                  formatter={(value) => [
                    `${formatNumber(value)} ${selectedUnit}`,
                    "Average",
                  ]}
                />
                <Legend />
                <Line
                  type="monotone"
                  dataKey="average"
                  name="Average concentration"
                  stroke="#3b82f6"
                  strokeWidth={3}
                  dot={{ r: 4 }}
                  activeDot={{ r: 6 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <p className="muted-text historical-empty">
            No yearly trend data is available for this selection.
          </p>
        )}
      </section>

      {/* Monthly trends */}
      <section className="dashboard-card">
        <div className="card-heading">
          <div>
            <h2>Month-wise Pollution Trends</h2>
            <p>
              Monthly average concentration
              {selectedUnit ? ` (${selectedUnit})` : ""}.
            </p>
          </div>
          <CalendarDays size={22} />
        </div>

        {chartLoading ? (
          <p className="muted-text historical-empty">
            Loading monthly trends...
          </p>
        ) : monthlyChartData.length > 0 ? (
          <div className="historical-chart">
            <ResponsiveContainer width="100%" height={330}>
              <LineChart
                data={monthlyChartData}
                margin={{ top: 15, right: 20, left: 5, bottom: 5 }}
              >
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis
                  dataKey="month"
                  tickFormatter={(value) => value}
                  minTickGap={25}
                />
                <YAxis />
                <Tooltip
                  formatter={(value) => [
                    `${formatNumber(value)} ${selectedUnit}`,
                    "Average",
                  ]}
                  labelFormatter={(label) => `Month: ${label}`}
                />
                <Legend />
                <Line
                  type="monotone"
                  dataKey="average"
                  name="Monthly average"
                  stroke="#10b981"
                  strokeWidth={2.5}
                  dot={false}
                  activeDot={{ r: 5 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <p className="muted-text historical-empty">
            No monthly trend data is available for this selection.
          </p>
        )}
      </section>

      {/* Monthly data table */}
      <section className="dashboard-card">
        <div className="card-heading">
          <div>
            <h2>Monthly Data Details</h2>
            <p>Aggregated monthly observations for the selected filters.</p>
          </div>
          <Database size={21} />
        </div>

        {monthlyChartData.length > 0 ? (
          <div className="historical-table-wrapper">
            <table className="historical-table">
              <thead>
                <tr>
                  <th>Month</th>
                  <th>Average</th>
                  <th>Unit</th>
                </tr>
              </thead>
              <tbody>
                {monthlyChartData.map((row) => (
                  <tr key={row.month}>
                    <td>{row.month}</td>
                    <td>{formatNumber(row.average)}</td>
                    <td>{selectedUnit || "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="muted-text historical-empty">
            No monthly records to display.
          </p>
        )}
      </section>
    </div>
  );
}