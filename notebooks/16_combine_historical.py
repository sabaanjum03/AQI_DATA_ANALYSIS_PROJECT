
import pandas as pd
from pathlib import Path

# Historical files
files = [
    "data/raw/historical/india_historical_2015.csv",
    "data/raw/historical/india_historical_2020.csv",
    "data/raw/historical/india_historical_2024.csv"
]

all_data = []

# Load all historical datasets
for file in files:

    print(f"\nLoading: {file}")

    df = pd.read_csv(file)

    print("Records:", len(df))

    all_data.append(df)


# Combine datasets
historical_df = pd.concat(
    all_data,
    ignore_index=True
)

# Convert dates
historical_df["period_start"] = pd.to_datetime(
    historical_df["period_start"],
    errors="coerce"
)

# Extract year
historical_df["year"] = (
    historical_df["period_start"].dt.year
)

# Remove exact duplicate rows
before = len(historical_df)

historical_df = historical_df.drop_duplicates()

after = len(historical_df)

print("\nExact duplicates removed:", before - after)

# Sort records
historical_df = historical_df.sort_values(
    ["year", "requested_city", "parameter_name", "period_start"]
)

# Save combined dataset
output = Path("data/processed/historical")
output.mkdir(parents=True, exist_ok=True)

historical_df.to_csv(
    output / "india_historical_master.csv",
    index=False
)

# Summary
print("\n========== MASTER DATASET ==========")

print("Total records:", len(historical_df))

print("\nYear-wise records:")
print(historical_df.groupby("year").size())

print("\nCity-wise records:")
print(historical_df.groupby("requested_city").size())

print("\nPollutant-wise records:")
print(historical_df.groupby("parameter_name").size())

print("\nUnique stations:", historical_df["station_id"].nunique())

print("\nMissing geographical information:")

print(
    historical_df[
        ["city_name", "state_name", "latitude", "longitude"]
    ].isnull().sum()
)

print("\nHistorical master dataset created successfully!")
