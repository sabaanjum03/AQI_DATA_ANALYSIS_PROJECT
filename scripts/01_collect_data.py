
import os
import requests
import pandas as pd
from dotenv import load_dotenv
from pathlib import Path

# 1. Load environment variables
load_dotenv()

API_KEY = os.getenv("AQI_API_KEY")

if not API_KEY:
    raise ValueError("API key missing! Check your .env file.")

# 2. API configuration
BASE_URL = "https://airquality.xkdr.org/v1"

HEADERS = {
    "Authorization": f"Bearer {API_KEY}"
}

# 3. Define our data request
params = {
    "city": "Delhi",
    "parameter": "PM2.5",
    "start": "2024-11-01",
    "end": "2024-11-30",
    "agg": "daily",
    "format": "csv"
}

# 4. Fetch data from API
print("Connecting to air quality API...")

response = requests.get(
    f"{BASE_URL}/measurements",
    headers=HEADERS,
    params=params,
    timeout=60
)

response.raise_for_status()

# 5. Check if results were truncated
if response.headers.get("X-Truncated", "false").lower() == "true":
    raise RuntimeError("Data was truncated. Narrow the query.")

# 6. Convert CSV response into DataFrame
from io import StringIO

df = pd.read_csv(StringIO(response.text))

if df.empty:
    raise ValueError("No data received. Check your filters.")

# 7. Basic data inspection
print("\nData collected successfully!")

print("\nFirst 5 records:")
print(df.head())

print("\nDataset information:")
print(df.info())

print("\nMissing values:")
print(df.isnull().sum())

# 8. Save dataset
output_folder = Path("data/raw")
output_folder.mkdir(parents=True, exist_ok=True)

output_file = output_folder / "delhi_pm25_nov_2024.csv"

df.to_csv(output_file, index=False)

print("\nTotal records:", len(df))
print("Saved to:", output_file)
