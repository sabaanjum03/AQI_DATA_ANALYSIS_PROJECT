
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path

sns.set_theme(style="darkgrid")

# Load historical master dataset
df = pd.read_csv(
    "data/processed/historical/india_historical_master.csv"
)

df["period_start"] = pd.to_datetime(
    df["period_start"],
    errors="coerce"
)

df["year"] = df["period_start"].dt.year

output = Path("data/processed/historical/analysis")
output.mkdir(parents=True, exist_ok=True)


# =====================================
# 1. STATION-LEVEL ANNUAL AVERAGES
# =====================================

# First calculate each station's annual average.
station_annual = (
    df.groupby(
        [
            "year",
            "requested_city",
            "parameter_name",
            "station_id"
        ]
    )
    .agg(
        station_avg=("mean", "mean"),
        records=("mean", "count")
    )
    .reset_index()
)

# Then give each station equal weight.
annual_summary = (
    station_annual.groupby(
        ["year", "requested_city", "parameter_name"]
    )
    .agg(
        annual_mean=("station_avg", "mean"),
        stations=("station_id", "nunique"),
        total_records=("records", "sum")
    )
    .reset_index()
)

print("\n--- ANNUAL POLLUTION SUMMARY ---")
print(annual_summary.round(2))


# =====================================
# 2. PM2.5 YEARLY COMPARISON
# =====================================

pm25 = annual_summary[
    annual_summary["parameter_name"] == "PM2.5"
]

plt.figure(figsize=(11, 6))

sns.lineplot(
    data=pm25,
    x="year",
    y="annual_mean",
    hue="requested_city",
    marker="o",
    linewidth=2
)

plt.title("Historical PM2.5 Trends Across Cities")
plt.xlabel("Year")
plt.ylabel("PM2.5 (µg/m³)")
plt.xticks([2015, 2020, 2024])
plt.tight_layout()

plt.savefig(
    output / "historical_pm25_trend.png",
    dpi=150
)

plt.show()


# =====================================
# 3. PM10 YEARLY COMPARISON
# =====================================

pm10 = annual_summary[
    annual_summary["parameter_name"] == "PM10"
]

plt.figure(figsize=(11, 6))

sns.lineplot(
    data=pm10,
    x="year",
    y="annual_mean",
    hue="requested_city",
    marker="o"
)

plt.title("Historical PM10 Trends Across Cities")
plt.xlabel("Year")
plt.ylabel("PM10 (µg/m³)")
plt.xticks([2015, 2020, 2024])
plt.tight_layout()

plt.savefig(
    output / "historical_pm10_trend.png",
    dpi=150
)

plt.show()


# =====================================
# 4. NO2 YEARLY COMPARISON
# =====================================

no2 = annual_summary[
    annual_summary["parameter_name"] == "NO2"
]

plt.figure(figsize=(11, 6))

sns.lineplot(
    data=no2,
    x="year",
    y="annual_mean",
    hue="requested_city",
    marker="o"
)

plt.title("Historical NO2 Trends Across Cities")
plt.xlabel("Year")
plt.ylabel("NO2 (µg/m³)")
plt.xticks([2015, 2020, 2024])
plt.tight_layout()

plt.savefig(
    output / "historical_no2_trend.png",
    dpi=150
)

plt.show()


# =====================================
# 5. YEAR-OVER-YEAR CHANGE
# =====================================

annual_summary = annual_summary.sort_values("year")

annual_summary["previous_year_mean"] = (
    annual_summary.groupby(
        ["requested_city", "parameter_name"]
    )["annual_mean"].shift(1)
)

annual_summary["percentage_change"] = (
    (
        annual_summary["annual_mean"]
        - annual_summary["previous_year_mean"]
    )
    / annual_summary["previous_year_mean"]
) * 100

print("\n--- YEAR-OVER-YEAR CHANGE ---")

print(
    annual_summary[
        [
            "year",
            "requested_city",
            "parameter_name",
            "annual_mean",
            "percentage_change"
        ]
    ].round(2)
)


# =====================================
# 6. STATION COVERAGE BY YEAR
# =====================================

coverage = (
    df.groupby("year")
    .agg(
        total_stations=("station_id", "nunique"),
        total_records=("station_id", "count"),
        total_cities=("requested_city", "nunique")
    )
    .reset_index()
)

print("\n--- HISTORICAL STATION COVERAGE ---")
print(coverage)


# =====================================
# 7. SAVE ANALYTICAL RESULTS
# =====================================

annual_summary.to_csv(
    output / "annual_pollution_summary.csv",
    index=False
)

coverage.to_csv(
    output / "historical_station_coverage.csv",
    index=False
)

print("\nHistorical analysis completed successfully!")
