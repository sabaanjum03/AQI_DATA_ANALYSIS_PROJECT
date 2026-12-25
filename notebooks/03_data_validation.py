
import pandas as pd

# Load original dataset
df = pd.read_csv("data/raw/delhi_pm25_nov_2024.csv")

# Convert date column into datetime
df["period_start"] = pd.to_datetime(
    df["period_start"],
    errors="coerce"
)

# 1. Check date range
print("\n--- DATE RANGE ---")
print("Starting date:", df["period_start"].min())
print("Ending date:", df["period_start"].max())

# 2. Check records per station
print("\n--- STATION RECORD COUNTS ---")
station_counts = df["station_id"].value_counts()
print(station_counts)

# 3. Check daily coverage
print("\n--- DAILY RECORD COUNTS ---")
print(df["period_start"].value_counts().sort_index())

# 4. Check incomplete hourly observations
print("\n--- INCOMPLETE OBSERVATIONS ---")
print(df[df["n"] < 24][["station_id", "period_start", "n"]])

# 5. Investigate high PM2.5 values
print("\n--- HIGHEST PM2.5 VALUES ---")
print(
    df.nlargest(10, "mean")[
        ["station_id", "period_start", "mean", "min", "max", "n"]
    ]
)

# 6. Check invalid or unusual values
print("\n--- INVALID VALUES ---")
print("Negative mean:", (df["mean"] < 0).sum())
print("Negative minimum:", (df["min"] < 0).sum())
print("Maximum below minimum:", (df["max"] < df["min"]).sum())
print("Missing dates:", df["period_start"].isna().sum())

# 7. Save validated copy
df.to_csv(
    "data/processed/delhi_pm25_validated.csv",
    index=False
)

print("\nValidation completed!")



# 8. Observation coverage analysis

print("\n--- OBSERVATION COUNT DISTRIBUTION ---")
print(df["n"].value_counts().sort_index())

print("\n--- RECORDS WITH COMPLETE 24-HOUR DATA ---")
print((df["n"] == 24).sum())

print("\n--- RECORDS WITH INCOMPLETE DATA ---")
print((df["n"] < 24).sum())

print("\n--- STATION COVERAGE ---")

coverage = df.groupby("station_id").agg(
    total_days=("period_start", "count"),
    complete_days=("n", lambda x: (x == 24).sum()),
    avg_observations=("n", "mean"),
    avg_pm25=("mean", "mean")
)

print(coverage.sort_values(
    "avg_pm25",
    ascending=False
))

print("\n--- DAILY STATION COVERAGE ---")

daily_coverage = df.groupby("period_start").agg(
    total_stations=("station_id", "nunique"),
    avg_pm25=("mean", "mean")
)

print(daily_coverage)
