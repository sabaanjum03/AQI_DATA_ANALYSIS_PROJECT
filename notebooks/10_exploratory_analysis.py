
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Set chart style
sns.set_theme(style="darkgrid")

# Load dataset
df = pd.read_csv(
    "data/processed/india_multi_city_checked.csv"
)

df["period_start"] = pd.to_datetime(df["period_start"])

# Create output folder
import os
os.makedirs("data/processed/charts", exist_ok=True)


# --------------------------------
# CHART 1: CITY-WISE PM2.5
# --------------------------------

pm25 = df[df["parameter_name"] == "PM2.5"]

city_pm25 = (
    pm25.groupby("requested_city")["mean"]
    .mean()
    .sort_values(ascending=False)
)

plt.figure(figsize=(10, 5))

sns.barplot(
    x=city_pm25.index,
    y=city_pm25.values
)

plt.title("Average PM2.5 Concentration by City")
plt.xlabel("City")
plt.ylabel("PM2.5 (µg/m³)")
plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig(
    "data/processed/charts/city_pm25.png",
    dpi=150
)

plt.show()


# --------------------------------
# CHART 2: POLLUTANT COMPARISON
# --------------------------------

pollutant_avg = (
    df.groupby("parameter_name")["mean"]
    .mean()
    .reset_index()
)

plt.figure(figsize=(9, 5))

sns.barplot(
    data=pollutant_avg,
    x="parameter_name",
    y="mean"
)

plt.title("Average Pollutant Concentration")
plt.xlabel("Pollutant")
plt.ylabel("Concentration (µg/m³)")

plt.tight_layout()

plt.savefig(
    "data/processed/charts/pollutant_comparison.png",
    dpi=150
)

plt.show()


# --------------------------------
# CHART 3: DAILY PM2.5 TREND
# --------------------------------

daily_pm25 = (
    pm25.groupby(
        ["period_start", "requested_city"]
    )["mean"]
    .mean()
    .reset_index()
)

plt.figure(figsize=(12, 6))

sns.lineplot(
    data=daily_pm25,
    x="period_start",
    y="mean",
    hue="requested_city",
    marker="o"
)

plt.title("Daily PM2.5 Trends Across Cities")
plt.xlabel("Date")
plt.ylabel("PM2.5 (µg/m³)")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    "data/processed/charts/daily_pm25_trend.png",
    dpi=150
)

plt.show()


# --------------------------------
# CHART 4: TOP 10 STATIONS
# --------------------------------

top_stations = (
    pm25.groupby("station_name")["mean"]
    .mean()
    .nlargest(10)
    .sort_values()
)

plt.figure(figsize=(10, 6))

sns.barplot(
    x=top_stations.values,
    y=top_stations.index
)

plt.title("Top 10 Stations by Average PM2.5")
plt.xlabel("PM2.5 (µg/m³)")
plt.ylabel("Monitoring Station")

plt.tight_layout()

plt.savefig(
    "data/processed/charts/top_10_stations.png",
    dpi=150
)

plt.show()

print("\nAll four charts created successfully!")
