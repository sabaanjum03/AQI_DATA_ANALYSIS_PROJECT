
import json
import pandas as pd
from pathlib import Path

# Load station catalogue
file_path = Path("data/raw/catalogue/stations.json")

with open(file_path, "r", encoding="utf-8") as file:
    response = json.load(file)

stations = response["data"]

# Convert station records into DataFrame
df = pd.DataFrame(stations)

print("\n--- STATION DATA ---")
print(df.head())

print("\n--- DATASET SHAPE ---")
print(df.shape)

print("\n--- AVAILABLE COLUMNS ---")
print(df.columns.tolist())

# Check geographical coverage
print("\n--- STATE-WISE STATION COUNT ---")
print(
    df.groupby("state_name")["station_id"]
    .nunique()
    .sort_values(ascending=False)
)

print("\n--- CITY-WISE STATION COUNT ---")
print(
    df.groupby("city_name")["station_id"]
    .nunique()
    .sort_values(ascending=False)
)

# Check latest station observations
print("\n--- LATEST STATION RECORDS ---")

df["last_seen"] = pd.to_datetime(
    df["last_seen"],
    errors="coerce",
    utc=True
)

print(
    df.nlargest(10, "last_seen")[
        ["station_name", "state_name", "city_name", "last_seen"]
    ]
)

# Save station master
output = Path("data/processed")
output.mkdir(parents=True, exist_ok=True)

df.to_csv(
    output / "station_master.csv",
    index=False
)

# Create station-parameter mapping
mapping = df[
    ["station_id", "city_name", "state_name", "parameters"]
].explode("parameters")

mapping = mapping.rename(
    columns={"parameters": "parameter_name"}
)

mapping.to_csv(
    output / "station_parameter_mapping.csv",
    index=False
)

print("\nStation master created successfully!")
print("Total stations:", df["station_id"].nunique())
print("Total station-parameter combinations:", len(mapping))
