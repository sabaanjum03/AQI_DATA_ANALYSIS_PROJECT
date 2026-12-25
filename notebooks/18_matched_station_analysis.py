
import pandas as pd
from pathlib import Path

# Load master dataset
df = pd.read_csv(
    "data/processed/historical/india_historical_master.csv"
)

df["period_start"] = pd.to_datetime(
    df["period_start"],
    errors="coerce"
)

df["year"] = df["period_start"].dt.year

YEARS = [2015, 2020, 2024]

df = df[df["year"].isin(YEARS)].copy()


# =====================================
# 1. CALCULATE STATION YEARLY AVERAGE
# =====================================

station_data = (
    df.groupby(
        [
            "requested_city",
            "parameter_name",
            "station_id",
            "year"
        ]
    )
    .agg(
        station_mean=("mean", "mean"),
        observations=("mean", "count")
    )
    .reset_index()
)


# =====================================
# 2. FIND MATCHED STATIONS
# =====================================

matched_counts = (
    station_data.groupby(
        [
            "requested_city",
            "parameter_name",
            "station_id"
        ]
    )["year"]
    .nunique()
    .reset_index(name="years_available")
)

matched_stations = matched_counts[
    matched_counts["years_available"] == len(YEARS)
]

matched_data = station_data.merge(
    matched_stations[
        [
            "requested_city",
            "parameter_name",
            "station_id"
        ]
    ],
    on=[
        "requested_city",
        "parameter_name",
        "station_id"
    ],
    how="inner"
)


# =====================================
# 3. COMPARE MATCHED STATIONS
# =====================================

matched_summary = (
    matched_data.groupby(
        [
            "year",
            "requested_city",
            "parameter_name"
        ]
    )
    .agg(
        average_pollution=("station_mean", "mean"),
        matched_stations=("station_id", "nunique")
    )
    .reset_index()
)


# =====================================
# 4. CALCULATE PERIOD CHANGE
# =====================================

matched_summary = matched_summary.sort_values(
    ["requested_city", "parameter_name", "year"]
)

matched_summary["previous_value"] = (
    matched_summary.groupby(
        ["requested_city", "parameter_name"]
    )["average_pollution"].shift(1)
)

matched_summary["previous_year"] = (
    matched_summary.groupby(
        ["requested_city", "parameter_name"]
    )["year"].shift(1)
)

matched_summary["percentage_change"] = (
    (
        matched_summary["average_pollution"]
        - matched_summary["previous_value"]
    )
    / matched_summary["previous_value"]
) * 100

matched_summary["interval_years"] = (
    matched_summary["year"]
    - matched_summary["previous_year"]
)


# =====================================
# 5. SAVE RESULTS
# =====================================

output = Path(
    "data/processed/historical/analysis"
)

output.mkdir(parents=True, exist_ok=True)

matched_summary.to_csv(
    output / "matched_station_comparison.csv",
    index=False
)

print("\n--- MATCHED STATION COUNTS ---")

print(
    matched_stations.groupby(
        ["requested_city", "parameter_name"]
    ).size()
)

print("\n--- MATCHED STATION ANALYSIS ---")

print(
    matched_summary.round(2).to_string(index=False)
)

print("\nMatched station analysis completed!")
