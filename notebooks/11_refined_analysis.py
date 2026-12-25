
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

sns.set_theme(style="darkgrid")

# Load data
df = pd.read_csv(
    "data/processed/india_multi_city_checked.csv"
)

df["period_start"] = pd.to_datetime(df["period_start"])

output = Path("data/processed/refined")
output.mkdir(parents=True, exist_ok=True)

# =====================================
# 1. CITY-DAY AGGREGATION
# =====================================

city_daily = (
    df.groupby(
        ["requested_city", "parameter_name", "period_start"]
    )
    .agg(
        daily_mean=("mean", "mean"),
        station_count=("station_id", "nunique")
    )
    .reset_index()
)

# Equal weight to each available city-day
city_summary = (
    city_daily.groupby(
        ["requested_city", "parameter_name"]
    )
    .agg(
        avg_concentration=("daily_mean", "mean"),
        days_available=("period_start", "nunique"),
        avg_stations=("station_count", "mean")
    )
    .reset_index()
)

print("\n--- REFINED CITY SUMMARY ---")
print(city_summary.round(2))

# =====================================
# 2. CITY-WISE PM2.5 COMPARISON
# =====================================

pm25_city = city_summary[
    city_summary["parameter_name"] == "PM2.5"
].sort_values("avg_concentration", ascending=False)

plt.figure(figsize=(10, 5))

sns.barplot(
    data=pm25_city,
    x="requested_city",
    y="avg_concentration"
)

plt.title("City-wise Average PM2.5")
plt.xlabel("City")
plt.ylabel("PM2.5 (µg/m³)")
plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig(output / "refined_city_pm25.png", dpi=150)
plt.show()

# =====================================
# 3. SEPARATE POLLUTANT COMPARISON
# =====================================

fig, axes = plt.subplots(1, 3, figsize=(16, 5))

for ax, pollutant in zip(
    axes,
    ["PM2.5", "PM10", "NO2"]
):

    temp = city_summary[
        city_summary["parameter_name"] == pollutant
    ]

    sns.barplot(
        data=temp,
        x="requested_city",
        y="avg_concentration",
        ax=ax
    )

    ax.set_title(pollutant)
    ax.set_xlabel("City")
    ax.set_ylabel("Mean concentration")
    ax.tick_params(axis="x", rotation=45)

plt.tight_layout()
plt.savefig(output / "pollutant_city_comparison.png", dpi=150)
plt.show()

# =====================================
# 4. DELHI SPIKE INVESTIGATION
# =====================================

delhi = df[
    (df["requested_city"] == "Delhi") &
    (df["parameter_name"] == "PM2.5")
]

delhi_daily = (
    delhi.groupby("period_start")
    .agg(
        daily_mean=("mean", "mean"),
        stations=("station_id", "nunique"),
        observations=("n", "sum")
    )
    .reset_index()
)

print("\n--- DELHI DAILY PM2.5 ---")
print(delhi_daily.round(2))

# =====================================
# 5. STATION RANKING
# =====================================

station_summary = (
    df[df["parameter_name"] == "PM2.5"]
    .groupby(
        ["requested_city", "station_id", "station_name"]
    )
    .agg(
        avg_pm25=("mean", "mean"),
        available_days=("period_start", "nunique"),
        avg_observations=("n", "mean")
    )
    .reset_index()
)

# Require at least 20 available days
station_summary = station_summary[
    (station_summary["available_days"] >= 20) &
    (station_summary["avg_observations"] >= 18)
]

top_stations = station_summary.nlargest(
    10,
    "avg_pm25"
)

print("\n--- TOP 10 STATIONS ---")
print(top_stations.round(2))

# =====================================
# 6. EXPORT RESULTS
# =====================================

city_summary.to_csv(
    output / "city_summary.csv",
    index=False
)

city_daily.to_csv(
    output / "city_daily.csv",
    index=False
)

station_summary.to_csv(
    output / "station_summary.csv",
    index=False
)

delhi_daily.to_csv(
    output / "delhi_daily_analysis.csv",
    index=False
)

print("\nRefined analysis completed successfully!")
