
import { useEffect, useState } from "react";
import { MapPin, RefreshCw, Radio } from "lucide-react";
import { getStations, getCities } from "../services/api";

export default function MonitoringStations() {
  const [stations, setStations] = useState([]);
  const [cities, setCities] = useState([]);
  const [search, setSearch] = useState("");
  const [selectedCity, setSelectedCity] = useState("All");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadData() {
    setLoading(true);
    setError("");

    try {
      const [stationData, cityData] = await Promise.all([
        getStations(),
        getCities(),
      ]);

      setStations(stationData);
      setCities(cityData);
    } catch (err) {
      console.error(err);
      setError("Unable to load monitoring stations.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadData();
  }, []);

  const filteredStations = stations.filter((station) => {
    const matchesSearch =
      station.station_name?.toLowerCase().includes(search.toLowerCase()) ||
      station.station_id?.toLowerCase().includes(search.toLowerCase());

    const matchesCity =
      selectedCity === "All" ||
      String(station.city_id) === selectedCity;

    return matchesSearch && matchesCity;
  });

  return (
    <div>
      <header className="topbar">
        <div>
          <h1>Monitoring Stations</h1>
          <p>Explore registered air quality monitoring stations.</p>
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

      {error && <div className="error-message">{error}</div>}

      <section className="dashboard-card">
        <div className="card-heading">
          <div>
            <h2>Station Directory</h2>
            <p>
              {loading
                ? "Loading stations..."
                : `${filteredStations.length} stations found`}
            </p>
          </div>
          <Radio size={22} />
        </div>

        <div className="filter-row">
          <input
            type="text"
            placeholder="Search station name or ID..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />

          <select
            value={selectedCity}
            onChange={(e) => setSelectedCity(e.target.value)}
          >
            <option value="All">All Cities</option>

            {cities.map((city) => (
              <option key={city.city_id} value={String(city.city_id)}>
                {city.city_name}
              </option>
            ))}
          </select>
        </div>

        {loading ? (
          <p>Loading stations...</p>
        ) : filteredStations.length === 0 ? (
          <p className="empty-message">
            No matching stations found.
          </p>
        ) : (
          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>Station ID</th>
                  <th>Station Name</th>
                  <th>City</th>
                  <th>Latitude</th>
                  <th>Longitude</th>
                  <th>Source</th>
                </tr>
              </thead>

              <tbody>
                {filteredStations.map((station) => {
                  const city = cities.find(
                    (item) => item.city_id === station.city_id
                  );

                  return (
                    <tr key={station.station_id}>
                      <td>{station.station_id}</td>
                      <td>
                        <MapPin size={15} />
                        {station.station_name}
                      </td>
                      <td>{city?.city_name || station.city_id}</td>
                      <td>{station.latitude ?? "—"}</td>
                      <td>{station.longitude ?? "—"}</td>
                      <td>{station.source || "—"}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
