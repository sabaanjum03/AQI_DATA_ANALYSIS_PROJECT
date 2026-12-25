
import os
import requests
import pandas as pd

from io import StringIO
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("AQI_API_KEY")

BASE_URL = "https://airquality.xkdr.org/v1/measurements"

HEADERS = {
    "Authorization": f"Bearer {API_KEY}"
}

# Selected cities
cities = [
    "Delhi",
    "Mumbai",
    "Hyderabad",
    "Bengaluru",
    "Chennai"
]

# Selected pollutants
pollutants = [
    "PM2.5",
    "PM10",
    "NO2"
]

all_data = []

# Collect data city by city
for city in cities:

    print(f"\nCollecting data for {city}...")

    params = [
        ("city", city),
        *[("parameter", p) for p in pollutants],
        ("start", "2024-11-01"),
        ("end", "2024-11-30"),
        ("agg", "daily"),
        ("format", "csv")
    ]

    try:

        response = requests.get(
            BASE_URL,
            headers=HEADERS,
            params=params,
            timeout=90
        )

        response.raise_for_status()

        if response.headers.get(
            "X-Truncated", "false"
        ).lower() == "true":

            raise RuntimeError(
                f"Data truncated for {city}"
            )

        city_df = pd.read_csv(
            StringIO(response.text)
        )

        if city_df.empty:
            print(f"No data available for {city}")
            continue

        city_df["requested_city"] = city

        all_data.append(city_df)

        print("Records collected:", len(city_df))

        print(
            "Pollutants found:",
            city_df["parameter_name"].unique()
        )

    except requests.RequestException as error:

        print(f"API error for {city}: {error}")

if not all_data:
    raise RuntimeError("No data collected!")

# Combine all city data
final_df = pd.concat(
    all_data,
    ignore_index=True
)

# Attach station geography
stations = pd.read_csv(
    "data/processed/station_master.csv"
)

station_columns = [
    "station_id",
    "station_name",
    "city_name",
    "state_name",
    "latitude",
    "longitude",
    "source"
]

final_df = final_df.merge(
    stations[station_columns],
    on="station_id",
    how="left"
)

# Save combined dataset
output = Path("data/raw/india_multi_city")
output.mkdir(parents=True, exist_ok=True)

file_path = output / "india_multi_city_nov_2024.csv"

final_df.to_csv(
    file_path,
    index=False
)

print("\n========== COLLECTION SUMMARY ==========")

print("Total records:", len(final_df))

print("\nCity-wise records:")
print(final_df.groupby("requested_city").size())

print("\nPollutant-wise records:")
print(final_df.groupby("parameter_name").size())

print("\nUnique stations:", final_df["station_id"].nunique())

print("\nSaved successfully:", file_path)
