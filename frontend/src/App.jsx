
import { useEffect, useState } from "react";
import {
  Activity,
  Wind,
  MapPin,
  Database,
  LayoutDashboard,
  Building2,
  FlaskConical,
  TrendingUp,
  Radio,
  RefreshCw,
  CheckCircle2,
  AlertCircle,
} from "lucide-react";

import {
  getHealth,
  getCities,
  getPollutants,
  getStations,
  getHistoricalSummary,
} from "./services/api";

import "./App.css";

function App() {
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
      const results = await Promise.all([
        getHealth(),
        getCities(),
        getPollutants(),
        getStations(),
        getHistoricalSummary(),
      ]);

      setData({
        health: results[0],
        cities: results[1],
        pollutants: results[2],
        stations: results[3],
        summary: results[4],
      });
    } catch (err) {
      console.error(err);
      setError("Unable to load dashboard data. Check your backend server.");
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
      value: summary.total_records?.toLocaleString("en-IN") ?? "—",
      icon: Database,
      color: "blue",
      description: "Historical observations",
    },
    {
      title: "Monitoring Stations",
      value: summary.total_stations ?? data.stations.length,
      icon: Radio,
      color: "green",
      description: "Registered stations",
    },
    {
      title: "Pollutants Tracked",
      value: summary.total_pollutants ?? data.pollutants.length,
      icon: FlaskConical,
      color: "purple",
      description: "Pollutant categories",
    },
    {
      title: "Overall Average",
      value: summary.overall_average ?? "—",
      icon: Activity,
      color: "orange",
      description: "Historical average",
    },
  ];

  return (
    <div className="app-layout">

      {/* Sidebar */}
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <Wind size={25} />
          </div>
          <div>
            <h2>AQI360</h2>
            <span>Air Quality Analytics</span>
          </div>
        </div>

        <div className="nav-label">MAIN MENU</div>

        <nav className="navigation">
          <a href="#overview" className="nav-item active">
            <LayoutDashboard size={19} />
            <span>Overview</span>
          </a>

          <a href="#cities" className="nav-item">
            <Building2 size={19} />
            <span>City Analysis</span>
          </a>

          <a href="#pollutants" className="nav-item">
            <FlaskConical size={19} />
            <span>Pollutant Analysis</span>
          </a>

          <a href="#historical" className="nav-item">
            <TrendingUp size={19} />
            <span>Historical Trends</span>
          </a>

          <a href="#stations" className="nav-item">
            <MapPin size={19} />
            <span>Monitoring Stations</span>
          </a>
        </nav>

        <div className="sidebar-bottom">
          <div className="system-status">
            <span className="status-dot"></span>
            <div>
              <strong>System Online</strong>
              <small>Database connected</small>
            </div>
          </div>
          <p>AQI360 Analytics © 2026</p>
        </div>
      </aside>

      {/* Main content */}
      <main className="main-content" id="overview">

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
            Refresh Data
          </button>
        </header>

        <section className="welcome-section">
          <div>
            <span className="welcome-tag">AIR QUALITY INTELLIGENCE</span>
            <h2>Welcome to AQI360</h2>
            <p>
              Monitor air quality, explore historical pollution
              patterns and understand environmental conditions.
            </p>
          </div>

          <div className="welcome-icon">
            <Wind size={65} />
          </div>
        </section>

        {error && (
          <div className="error-message">
            <AlertCircle size={18} />
            {error}
          </div>
        )}

        <section className="stats-section">
          <div className="section-heading">
            <div>
              <h2>Key Statistics</h2>
              <p>Overview of your air quality database</p>
            </div>
          </div>

          <div className="stats-grid">
            {stats.map((stat) => {
              const Icon = stat.icon;

              return (
                <div className="stat-card" key={stat.title}>
                  <div className={`stat-icon ${stat.color}`}>
                    <Icon size={23} />
                  </div>

                  <p className="stat-title">{stat.title}</p>

                  <h3>
                    {loading ? "..." : stat.value}
                  </h3>

                  <span className="stat-description">
                    {stat.description}
                  </span>
                </div>
              );
            })}
          </div>
        </section>

        <section className="content-grid">

          {/* Cities */}
          <div className="dashboard-card" id="cities">
            <div className="card-heading">
              <div>
                <h2>Monitored Cities</h2>
                <p>Available locations in the database</p>
              </div>
              <Building2 size={21} />
            </div>

            {loading ? (
              <p className="empty-message">Loading cities...</p>
            ) : (
              <div className="city-list">
                {data.cities.map((city) => (
                  <div className="city-item" key={city.city_id}>
                    <div className="city-avatar">
                      <MapPin size={18} />
                    </div>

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

          {/* Pollutants */}
          <div className="dashboard-card" id="pollutants">
            <div className="card-heading">
              <div>
                <h2>Tracked Pollutants</h2>
                <p>Pollutants monitored by AQI360</p>
              </div>
              <FlaskConical size={21} />
            </div>

            {loading ? (
              <p className="empty-message">Loading pollutants...</p>
            ) : (
              <div className="pollutant-list">
                {data.pollutants.map((pollutant) => (
                  <div
                    className="pollutant-item"
                    key={pollutant.pollutant_id}
                  >
                    <div>
                      <strong>{pollutant.parameter_name}</strong>
                      <span>{pollutant.unit}</span>
                    </div>
                    <span className="pollutant-status">
                      Tracked
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </section>

        {/* Historical information */}
        <section className="dashboard-card historical-card" id="historical">
          <div className="card-heading">
            <div>
              <h2>Historical Data Coverage</h2>
              <p>Available historical monitoring period</p>
            </div>
            <TrendingUp size={22} />
          </div>

          <div className="historical-info">
            <div>
              <span>First Recorded Date</span>
              <strong>
                {summary.first_date
                  ? summary.first_date.slice(0, 10)
                  : "—"}
              </strong>
            </div>

            <div>
              <span>Latest Recorded Date</span>
              <strong>
                {summary.last_date
                  ? summary.last_date.slice(0, 10)
                  : "—"}
              </strong>
            </div>
          </div>
        </section>

        <footer className="dashboard-footer">
          <span>AQI360 — Air Quality Monitoring & Analytics</span>

          <span className="connection-status">
            {data.health?.status === "healthy" ? (
              <>
                <CheckCircle2 size={15} />
                Backend Connected
              </>
            ) : (
              <>
                <AlertCircle size={15} />
                Connection unavailable
              </>
            )}
          </span>
        </footer>

      </main>
    </div>
  );
}

export default App;

