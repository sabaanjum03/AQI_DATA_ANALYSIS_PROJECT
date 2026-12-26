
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

// API functions
export const getHealth = () =>
  apiRequest("/api/health");

export const getCities = () =>
  apiRequest("/api/cities/");

export const getPollutants = () =>
  apiRequest("/api/pollutants/");

export const getStations = () =>
  apiRequest("/api/stations/");

export const getHistoricalSummary = () =>
  apiRequest("/api/historical/summary");
