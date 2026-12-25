
import os
import requests
import pandas as pd

from io import StringIO
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

API_KEY = os.getenv("AQI_API_KEY")

URL = "https://airquality.xkdr.org/v1/measurements"

headers = {
    "Authorization": f"Bearer {API_KEY}"
}

params = [
    ("city", "Delhi"),
    ("parameter", "PM2.5"),
    ("start", "2020-01-01"),
    ("end", "2020-12-31"),
    ("agg", "daily"),
    ("format", "csv")
]

print("Testing historical data: Delhi PM2.5, 2020")

response = requests.get(
    URL,
    headers=headers,
    params=params,
    timeout=90
)

response.raise_for_status()

print("\nHTTP status:", response.status_code)

print("Truncated:", response.headers.get(
    "X-Truncated", "false"
))

df = pd.read_csv(StringIO(response.text))

print("\n--- DATASET SHAPE ---")
print(df.shape)

print("\n--- FIRST 5 RECORDS ---")
print(df.head())

if not df.empty:

    print("\n--- DATE COVERAGE ---")

    df["period_start"] = pd.to_datetime(
        df["period_start"],
        errors="coerce"
    )

    print("First date:", df["period_start"].min())
    print("Last date:", df["period_start"].max())

    print("\n--- YEARLY SUMMARY ---")

    print(df["mean"].describe())

    if response.headers.get(
        "X-Truncated", "false"
    ).lower() == "true":

        print("\nWARNING: API returned truncated data.")

    else:

        output = Path("data/raw/historical_test")
        output.mkdir(parents=True, exist_ok=True)

        df.to_csv(
            output / "delhi_pm25_2020.csv",
            index=False
        )

        print("\nHistorical test saved successfully!")

else:

    print("\nNo historical records returned.")
