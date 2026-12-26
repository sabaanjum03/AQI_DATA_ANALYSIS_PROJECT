
import { useEffect, useState } from "react";
import { FlaskConical, RefreshCw } from "lucide-react";
import { getPollutants } from "../services/api";

export default function PollutantAnalysis() {
  const [pollutants, setPollutants] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadPollutants() {
    setLoading(true);
    setError("");

    try {
      const result = await getPollutants();
      setPollutants(result);
    } catch (err) {
      console.error(err);
      setError("Unable to load pollutants.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadPollutants();
  }, []);

  return (
    <div>
      <header className="topbar">
        <div>
          <h1>Pollutant Analysis</h1>
          <p>Explore pollutants tracked by AQI360.</p>
        </div>

        <button
          className="refresh-btn"
          onClick={loadPollutants}
          disabled={loading}
        >
          <RefreshCw size={16} />
          Refresh Data
        </button>
      </header>

      {error && <div className="error-message">{error}</div>}

      <section className="dashboard-card">
        <div className="card-heading">
          <div>
            <h2>Tracked Pollutants</h2>
            <p>Available pollutant categories and units</p>
          </div>
          <FlaskConical size={22} />
        </div>

        {loading ? (
          <p>Loading pollutants...</p>
        ) : pollutants.length === 0 ? (
          <p className="empty-message">
            No pollutants available.
          </p>
        ) : (
          <div className="pollutant-grid">
            {pollutants.map((item) => (
              <div
                className="pollutant-card"
                key={item.pollutant_id}
              >
                <div className="pollutant-symbol">
                  <FlaskConical size={24} />
                </div>

                <h2>{item.parameter_name}</h2>

                <p>Measurement Unit</p>

                <strong>{item.unit}</strong>

                <span className="pollutant-status">
                  Tracked by AQI360
                </span>
              </div>
            ))}
          </div>
        )}
      </section>

      <section className="dashboard-card">
        <div className="card-heading">
          <div>
            <h2>Understanding Pollutants</h2>
            <p>Common air pollution indicators</p>
          </div>
        </div>

        <div className="pollutant-explanations">
          <div>
            <strong>PM2.5</strong>
            <p>
              Fine particulate matter with a diameter of
              2.5 micrometres or less.
            </p>
          </div>

          <div>
            <strong>PM10</strong>
            <p>
              Particulate matter with a diameter of
              10 micrometres or less.
            </p>
          </div>

          <div>
            <strong>NO2</strong>
            <p>
              Nitrogen dioxide, a gaseous air pollutant
              associated with combustion.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}
