
import pandas as pd

# Load combined dataset
df = pd.read_csv(
    "data/raw/india_multi_city/india_multi_city_nov_2024.csv"
)

# Convert date
df["period_start"] = pd.to_datetime(
    df["period_start"],
    errors="coerce"
)

print("\n--- DATASET OVERVIEW ---")
print("Shape:", df.shape)
print("\nColumns:")
print(df.columns.tolist())

# 1. Missing values
print("\n--- MISSING VALUES ---")
print(df.isnull().sum())

# 2. Duplicate records
print("\n--- DUPLICATES ---")
print("Exact duplicates:", df.duplicated().sum())

# 3. Unique cities
print("\n--- CITY COUNT ---")
print(df["city_name"].nunique())

# 4. Unique stations
print("\n--- STATION COUNT ---")
print(df["station_id"].nunique())

# 5. Pollutant coverage by city
print("\n--- CITY AND POLLUTANT COVERAGE ---")

coverage = pd.crosstab(
    df["requested_city"],
    df["parameter_name"]
)

print(coverage)

# 6. Daily observation coverage
print("\n--- OBSERVATION COUNTS ---")
print(df["n"].value_counts().sort_index())

# 7. Statistical summary
print("\n--- POLLUTANT STATISTICS ---")

summary = df.groupby("parameter_name")["mean"].agg(
    ["count", "mean", "min", "max", "std"]
)

print(summary.round(2))

# 8. Check measurement validity
print("\n--- VALIDATION CHECKS ---")
print("Negative means:", (df["mean"] < 0).sum())
print("Missing dates:", df["period_start"].isna().sum())

# 9. Save quality-checked copy
df.to_csv(
    "data/processed/india_multi_city_checked.csv",
    index=False
)

print("\nQuality inspection completed!")
