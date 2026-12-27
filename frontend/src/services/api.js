
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

// Reusable API request function
async function apiRequest(endpoint) {
  try {
    const response = await fetch(`${API_BASE_URL}${endpoint}`);

    if (!response.ok) {
      throw new Error(`API Error: ${response.status}`);
    }

    return await response.json();

  } catch (error) {
    console.error(`Failed to fetch ${endpoint}:`, error);
    throw error;
  }
}

// Health API
export const getHealth = () =>
  apiRequest("/api/health");

// Cities API
export const getCities = () =>
  apiRequest("/api/cities/");

// Pollutants API
export const getPollutants = () =>
  apiRequest("/api/pollutants/");

// Monitoring Stations API
export const getStations = () =>
  apiRequest("/api/stations/");

// Historical Summary API
export const getHistoricalSummary = () =>
  apiRequest("/api/historical/summary");

// City-wise Analysis API
export const getCityWiseAnalysis = () =>
  apiRequest("/api/analysis/city-wise");

// Year-wise Historical Trends API
export const getHistoricalTrends = () =>
  apiRequest("/api/historical/trends");

// Monthly Historical Trends API
export const getMonthlyTrends = (filters = {}) => {
  const params = new URLSearchParams();

  if (filters.city_name) {
    params.append("city_name", filters.city_name);
  }

  if (filters.pollutant) {
    params.append("pollutant", filters.pollutant);
  }

  if (filters.start_date) {
    params.append("start_date", filters.start_date);
  }

  if (filters.end_date) {
    params.append("end_date", filters.end_date);
  }

  const query = params.toString();

  return apiRequest(
    `/api/historical/monthly-trends${query ? `?${query}` : ""}`
  );
};

// City-specific Historical Analysis API
export const getCityHistoricalAnalysis = (cityName) =>
  apiRequest(`/api/historical/city/${encodeURIComponent(cityName)}`);

// Station-specific Historical Analysis API
export const getStationHistoricalAnalysis = (stationId) =>
  apiRequest(`/api/historical/station/${encodeURIComponent(stationId)}`);



export const getDailyPollution = (filters = {}) => {
  const params = new URLSearchParams();

  if (filters.city_name) params.append("city_name", filters.city_name);
  if (filters.pollutant) params.append("pollutant", filters.pollutant);
  if (filters.station_id) params.append("station_id", filters.station_id);
  if (filters.start_date) params.append("start_date", filters.start_date);
  if (filters.end_date) params.append("end_date", filters.end_date);

  if (filters.limit) params.append("limit", filters.limit);
  if (filters.offset !== undefined) params.append("offset", filters.offset);

  const query = params.toString();

  return apiRequest(
    `/api/analysis/daily-pollution${query ? `?${query}` : ""}`
  );
};

export const getDailyPollutionSummary = (filters = {}) => {
  const params = new URLSearchParams();

  if (filters.city_name) params.append("city_name", filters.city_name);
  if (filters.pollutant) params.append("pollutant", filters.pollutant);
  if (filters.start_date) params.append("start_date", filters.start_date);
  if (filters.end_date) params.append("end_date", filters.end_date);

  const query = params.toString();

  return apiRequest(
    `/api/analysis/daily-pollution/summary${query ? `?${query}` : ""}`
  );
};

export const getDataQualitySummary = () =>
  apiRequest("/api/quality/summary");

export const getDataQualityIssues = (filters = {}) => {
  const params = new URLSearchParams();

  params.append("issue_type", filters.issue_type || "all");
  params.append("limit", filters.limit ?? 50);
  params.append("offset", filters.offset ?? 0);

  return apiRequest(`/api/quality/issues?${params.toString()}`);
};
