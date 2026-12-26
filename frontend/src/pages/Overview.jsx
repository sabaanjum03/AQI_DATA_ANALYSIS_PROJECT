
import { useEffect, useState } from "react";
import {
  Database,
  Radio,
  FlaskConical,
  Activity,
  MapPin,
  Building2,
  TrendingUp,
  RefreshCw,
} from "lucide-react";

import {
  getHealth,
  getCities,
  getPollutants,
  getStations,
  getHistoricalSummary,
} from "../services/api";

import StatCard from "../components/StatCard";

export default function Overview() {
  const [data, setData] = useState({
    health: null,
    cities: [],
    pollutants: [],
    stations: [],
    summary: null,
  });

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadDashboard() {
    setLoading(true);
    setError("");

    try {
      const [
        health,
        cities,
        pollutants,
        stations,
        summary,
      ] = await Promise.all([
        getHealth(),
        getCities(),
        getPollutants(),
        getStations(),
        getHistoricalSummary(),
      ]);

      setData({
        health,
        cities,
        pollutants,
        stations,
        summary,
      });
    } catch (err) {
      console.error(err);
      setError("Unable to load dashboard data.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDashboard();
  }, []);

  const summary = data.summary || {};

  const stats = [
    {
      title: "Total Records",
      value: summary.total_records?.toLocaleString("en-IN"),
      description: "Historical observations",
      icon: Database,
      color: "blue",
    },
    {
      title: "Monitoring Stations",
      value: summary.total_stations ?? data.stations.length,
      description: "Registered stations",
      icon: Radio,
      color: "green",
    },
    {
      title: "Pollutants Tracked",
      value: summary.total_pollutants ?? data.pollutants.length,
      description: "Pollutant categories",
      icon: FlaskConical,
      color: "purple",
    },
    {
      title: "Overall Average",
      value: summary.overall_average ?? "—",
      description: "Historical average",
      icon: Activity,
      color: "orange",
    },
  ];

  return (
    <div>
      <header className="topbar">
        <div>
          <h1>Dashboard Overview</h1>
          <p>Air quality monitoring and analytics</p>
        </div>

        <button
          className="refresh-btn"
          onClick={loadDashboard}
          disabled={loading}
        >
          <RefreshCw size={16} />
          {loading ? "Loading..." : "Refresh Data"}
        </button>
      </header>

      {error && <div className="error-message">{error}</div>}

      <section className="welcome-section">
        <div>
          <span className="welcome-tag">
            AIR QUALITY INTELLIGENCE
          </span>

          <h2>Welcome to AQI360</h2>

          <p>
            Monitor air quality, explore historical pollution
            patterns and understand environmental conditions.
          </p>
        </div>

        <Activity size={65} />
      </section>

      <section className="stats-section">
        <div className="section-heading">
          <h2>Key Statistics</h2>
          <p>Overview of your air quality database</p>
        </div>

        <div className="stats-grid">
          {stats.map((stat) => (
            <StatCard
              key={stat.title}
              {...stat}
              value={loading ? "..." : stat.value}
            />
          ))}
        </div>
      </section>

      <section className="content-grid">
        <div className="dashboard-card">
          <div className="card-heading">
            <div>
              <h2>Monitored Cities</h2>
              <p>Available locations in database</p>
            </div>
            <Building2 />
          </div>

          {loading ? (
            <p>Loading cities...</p>
          ) : (
            <div className="city-list">
              {data.cities.map((city) => (
                <div className="city-item" key={city.city_id}>
                  <MapPin size={20} />

                  <div className="city-info">
                    <strong>{city.city_name}</strong>
                    <span>{city.state_name}</span>
                  </div>

                  <span className="city-status">Available</span>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="dashboard-card">
          <div className="card-heading">
            <div>
              <h2>Tracked Pollutants</h2>
              <p>Pollutants monitored by AQI360</p>
            </div>
            <FlaskConical />
          </div>

          {loading ? (
            <p>Loading pollutants...</p>
          ) : (
            <div className="pollutant-list">
              {data.pollutants.map((item) => (
                <div
                  className="pollutant-item"
                  key={item.pollutant_id}
                >
                  <div>
                    <strong>{item.parameter_name}</strong>
                    <span>{item.unit}</span>
                  </div>
                  <span className="pollutant-status">Tracked</span>
                </div>
              ))}
            </div>
          )}
        </div>
      </section>

      <section className="dashboard-card historical-card">
        <div className="card-heading">
          <div>
            <h2>Historical Data Coverage</h2>
            <p>Available monitoring period</p>
          </div>
          <TrendingUp />
        </div>

        <div className="historical-info">
          <div>
            <span>First Recorded Date</span>
            <strong>
              {summary.first_date?.slice(0, 10) || "—"}
            </strong>
          </div>

          <div>
            <span>Latest Recorded Date</span>
            <strong>
              {summary.last_date?.slice(0, 10) || "—"}
            </strong>
          </div>
        </div>
      </section>
    </div>
  );
}
