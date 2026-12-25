
import os
import time
import requests
import pandas as pd

from io import StringIO
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("AQI_API_KEY")

URL = "https://airquality.xkdr.org/v1/measurements"

HEADERS = {
    "Authorization": f"Bearer {API_KEY}"
}

CITIES = [
    "Delhi",
    "Mumbai",
    "Hyderabad",
    "Bengaluru",
    "Chennai"
]

POLLUTANTS = [
    "PM2.5",
    "PM10",
    "NO2"
]

YEAR = 2020

all_data = []

session = requests.Session()
session.headers.update(HEADERS)

for city in CITIES:

    print(f"\nCollecting {city} - {YEAR}")

    params = [
        ("city", city),
        *[("parameter", p) for p in POLLUTANTS],
        ("start", f"{YEAR}-01-01"),
        ("end", f"{YEAR}-12-31"),
        ("agg", "daily"),
        ("format", "csv")
    ]

    try:

        response = session.get(
            URL,
            params=params,
            timeout=120
        )

        response.raise_for_status()

        truncated = response.headers.get(
            "X-Truncated", "false"
        ).lower() == "true"

        if truncated:
            raise RuntimeError(
                f"Response truncated for {city}"
            )

        city_df = pd.read_csv(
            StringIO(response.text)
        )

        if city_df.empty:
            print("No records found!")
            continue

        city_df["requested_city"] = city
        city_df["requested_year"] = YEAR

        all_data.append(city_df)

        print("Records:", len(city_df))

        print(
            "Pollutants:",
            city_df["parameter_name"].unique()
        )

    except Exception as error:

        print(f"Error for {city}: {error}")

    time.sleep(1)


if not all_data:

    raise RuntimeError("No historical data collected!")


# Combine all cities
historical_df = pd.concat(
    all_data,
    ignore_index=True
)


# Attach geographical information
stations = pd.read_csv(
    "data/processed/station_master.csv"
)

historical_df = historical_df.merge(
    stations[
        [
            "station_id",
            "station_name",
            "city_name",
            "state_name",
            "latitude",
            "longitude"
        ]
    ],
    on="station_id",
    how="left"
)


# Save historical dataset
output = Path("data/raw/historical")
output.mkdir(parents=True, exist_ok=True)

file_path = output / "india_historical_2020.csv"

historical_df.to_csv(
    file_path,
    index=False
)


# Collection summary
print("\n========== HISTORICAL SUMMARY ==========")

print("Total records:", len(historical_df))

print("\nCity-wise records:")
print(
    historical_df.groupby("requested_city").size()
)

print("\nPollutant-wise records:")
print(
    historical_df.groupby("parameter_name").size()
)

print(
    "\nUnique stations:",
    historical_df["station_id"].nunique()
)

print("\nSaved:", file_path)

print("\n2020 historical collection completed!")
