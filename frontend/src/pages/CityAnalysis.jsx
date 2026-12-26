
import { useEffect, useMemo, useState } from "react";

import {
  Activity,
  TrendingUp,
  TrendingDown,
  Building2,
  RefreshCw,
  AlertCircle,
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

import { getCityWiseAnalysis } from "../services/api";

export default function CityAnalysis() {
  const [analysis, setAnalysis] = useState([]);
  const [selectedCity, setSelectedCity] = useState("All");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // Fetch city-wise analysis
  async function loadData() {
    setLoading(true);
    setError("");

    try {
      const result = await getCityWiseAnalysis();

      if (!Array.isArray(result)) {
        throw new Error("Unexpected API response format");
      }

      setAnalysis(result);
    } catch (err) {
      console.error("City analysis error:", err);
      setError("Unable to load city analysis data.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadData();
  }, []);

  // Get unique cities
  const cities = useMemo(() => {
    return [...new Set(analysis.map((item) => item.city_name))].sort();
  }, [analysis]);

  // Filter records by selected city
  const filteredData = useMemo(() => {
    if (selectedCity === "All") {
      return analysis;
    }

    return analysis.filter(
      (item) => item.city_name === selectedCity
    );
  }, [analysis, selectedCity]);

  // Calculate statistics
  const stats = useMemo(() => {
    if (!filteredData.length) {
      return {
        average: 0,
        maximum: 0,
        minimum: 0,
        pollutants: 0,
      };
    }

    const averages = filteredData.map(
      (item) => Number(item.average_value) || 0
    );

    const maximums = filteredData.map(
      (item) => Number(item.maximum_value) || 0
    );

    const minimums = filteredData.map(
      (item) => Number(item.minimum_value) || 0
    );

    return {
      average:
        averages.reduce((a, b) => a + b, 0) / averages.length,

      maximum: Math.max(...maximums),

      minimum: Math.min(...minimums),

      pollutants: filteredData.length,
    };
  }, [filteredData]);

  // Prepare average concentration chart
  const averageChartData = useMemo(() => {
    return filteredData.map((item) => ({
      pollutant: item.parameter_name,
      average: Number(item.average_value) || 0,
      maximum: Number(item.maximum_value) || 0,
      minimum: Number(item.minimum_value) || 0,
    }));
  }, [filteredData]);

  // Prepare maximum and minimum chart
  const rangeChartData = useMemo(() => {
    return filteredData.map((item) => ({
      pollutant: item.parameter_name,
      maximum: Number(item.maximum_value) || 0,
      minimum: Number(item.minimum_value) || 0,
    }));
  }, [filteredData]);

  // Prepare city comparison data
  const cityComparisonData = useMemo(() => {
    const result = {};

    analysis.forEach((item) => {
      const pollutant = item.parameter_name;

      if (!result[pollutant]) {
        result[pollutant] = {
          pollutant,
        };
      }

      result[pollutant][item.city_name] =
        Number(item.average_value) || 0;
    });

    return Object.values(result);
  }, [analysis]);

  const formatNumber = (value) =>
    Number(value).toLocaleString("en-IN", {
      maximumFractionDigits: 2,
    });

  return (
    <div className="city-analysis-page">

      {/* PAGE HEADER */}

      <header className="topbar">
        <div>
          <h1>City Analysis</h1>
          <p>
            Explore air pollution levels across monitored cities.
          </p>
        </div>

        <button
          className="refresh-btn"
          onClick={loadData}
          disabled={loading}
        >
          <RefreshCw size={16} />
          Refresh Data
        </button>
      </header>

      {/* ERROR */}

      {error && (
        <div className="error-message">
          <AlertCircle size={18} />
          {error}
        </div>
      )}

      {/* CITY FILTER */}

      <section className="filter-card">
        <div>
          <Building2 size={23} />

          <div>
            <h3>Select City</h3>
            <p>Filter pollution statistics by location</p>
          </div>
        </div>

        <select
          value={selectedCity}
          onChange={(e) => setSelectedCity(e.target.value)}
          disabled={loading}
        >
          <option value="All">All Cities</option>

          {cities.map((city) => (
            <option key={city} value={city}>
              {city}
            </option>
          ))}
        </select>
      </section>

      {/* STATISTICS */}

      <section className="stats-grid">

        <div className="stat-card">
          <div className="stat-icon blue">
            <Activity size={23} />
          </div>

          <p className="stat-title">Average Pollution</p>

          <h3>
            {loading ? "..." : formatNumber(stats.average)}
          </h3>

          <span className="stat-description">
            Across displayed pollutant groups
          </span>
        </div>

        <div className="stat-card">
          <div className="stat-icon orange">
            <TrendingUp size={23} />
          </div>

          <p className="stat-title">Maximum Recorded</p>

          <h3>
            {loading ? "..." : formatNumber(stats.maximum)}
          </h3>

          <span className="stat-description">
            Highest group maximum
          </span>
        </div>

        <div className="stat-card">
          <div className="stat-icon green">
            <TrendingDown size={23} />
          </div>

          <p className="stat-title">Minimum Recorded</p>

          <h3>
            {loading ? "..." : formatNumber(stats.minimum)}
          </h3>

          <span className="stat-description">
            Lowest group minimum
          </span>
        </div>

        <div className="stat-card">
          <div className="stat-icon purple">
            <Building2 size={23} />
          </div>

          <p className="stat-title">Pollutant Groups</p>

          <h3>
            {loading ? "..." : stats.pollutants}
          </h3>

          <span className="stat-description">
            City-pollutant combinations
          </span>
        </div>

      </section>

      {/* AVERAGE POLLUTION CHART */}

      <section className="dashboard-card chart-card">

        <div className="card-heading">
          <div>
            <h2>Pollutant Comparison</h2>
            <p>
              Average concentration by pollutant (µg/m³)
            </p>
          </div>

          <Activity size={22} />
        </div>

        {loading ? (
          <p className="empty-message">Loading chart...</p>
        ) : averageChartData.length === 0 ? (
          <p className="empty-message">No chart data available.</p>
        ) : (
          <ResponsiveContainer width="100%" height={350}>
            <BarChart
              data={averageChartData}
              margin={{
                top: 20,
                right: 20,
                left: 5,
                bottom: 10,
              }}
            >
              <CartesianGrid
                strokeDasharray="3 3"
                vertical={false}
              />

              <XAxis
                dataKey="pollutant"
                tick={{ fill: "#64748b", fontSize: 13 }}
              />

              <YAxis
                tick={{ fill: "#64748b", fontSize: 12 }}
              />

              <Tooltip
                formatter={(value) => [
                  formatNumber(value) + " µg/m³",
                  "Average",
                ]}
              />

              <Legend />

              <Bar
                dataKey="average"
                name="Average Concentration"
                fill="#2879cf"
                radius={[7, 7, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        )}

      </section>

      {/* MAXIMUM VS MINIMUM */}

      <section className="dashboard-card chart-card">

        <div className="card-heading">
          <div>
            <h2>Pollution Range Analysis</h2>
            <p>
              Maximum and minimum recorded concentration
            </p>
          </div>

          <TrendingUp size={22} />
        </div>

        {loading ? (
          <p className="empty-message">Loading chart...</p>
        ) : (
          <ResponsiveContainer width="100%" height={350}>
            <BarChart
              data={rangeChartData}
              margin={{
                top: 20,
                right: 20,
                left: 5,
                bottom: 10,
              }}
            >
              <CartesianGrid
                strokeDasharray="3 3"
                vertical={false}
              />

              <XAxis dataKey="pollutant" />

              <YAxis />

              <Tooltip />

              <Legend />

              <Bar
                dataKey="maximum"
                name="Maximum"
                fill="#e89542"
                radius={[5, 5, 0, 0]}
              />

              <Bar
                dataKey="minimum"
                name="Minimum"
                fill="#27a879"
                radius={[5, 5, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        )}

      </section>

      {/* CITY COMPARISON */}

      <section className="dashboard-card chart-card">

        <div className="card-heading">
          <div>
            <h2>City-wise Pollution Comparison</h2>
            <p>
              Average pollutant concentration across all cities
            </p>
          </div>

          <Building2 size={22} />
        </div>

        {loading ? (
          <p className="empty-message">Loading comparison...</p>
        ) : (
          <ResponsiveContainer width="100%" height={380}>
            <BarChart
              data={cityComparisonData}
              margin={{
                top: 20,
                right: 20,
                left: 5,
                bottom: 10,
              }}
            >
              <CartesianGrid
                strokeDasharray="3 3"
                vertical={false}
              />

              <XAxis dataKey="pollutant" />

              <YAxis />

              <Tooltip />

              <Legend />

              {cities.map((city, index) => {
                const colors = [
                  "#2879cf",
                  "#27a879",
                  "#e89542",
                  "#8966d5",
                  "#dc6680",
                ];

                return (
                  <Bar
                    key={city}
                    dataKey={city}
                    fill={colors[index % colors.length]}
                    name={city}
                    radius={[4, 4, 0, 0]}
                  />
                );
              })}
            </BarChart>
          </ResponsiveContainer>
        )}

      </section>

      {/* DATA TABLE */}

      <section className="dashboard-card">

        <div className="card-heading">
          <div>
            <h2>Detailed Pollution Statistics</h2>
            <p>
              Actual records retrieved from PostgreSQL
            </p>
          </div>

          <Activity size={22} />
        </div>

        {loading ? (
          <p>Loading records...</p>
        ) : (
          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>City</th>
                  <th>Pollutant</th>
                  <th>Average</th>
                  <th>Maximum</th>
                  <th>Minimum</th>
                  <th>Total Records</th>
                  <th>Unit</th>
                </tr>
              </thead>

              <tbody>
                {filteredData.map((item, index) => (
                  <tr
                    key={`${item.city_id}-${item.parameter_name}-${index}`}
                  >
                    <td>{item.city_name}</td>

                    <td>
                      <strong>{item.parameter_name}</strong>
                    </td>

                    <td>{formatNumber(item.average_value)}</td>

                    <td>{formatNumber(item.maximum_value)}</td>

                    <td>{formatNumber(item.minimum_value)}</td>

                    <td>
                      {Number(item.total_records).toLocaleString("en-IN")}
                    </td>

                    <td>{item.unit}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

      </section>

    </div>
  );
}
