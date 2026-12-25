
import pandas as pd

# Load our generated files
stations = pd.read_csv(
    "data/processed/station_master.csv"
)

mapping = pd.read_csv(
    "data/processed/station_parameter_mapping.csv"
)

# 1. State-wise coverage
print("\n--- STATE-WISE COVERAGE ---")

state_report = (
    stations.groupby("state_name")
    .agg(
        total_stations=("station_id", "nunique"),
        total_cities=("city_name", "nunique")
    )
    .sort_values("total_stations", ascending=False)
)

print(state_report)

# 2. City-wise coverage
print("\n--- TOP 20 CITIES ---")

city_report = (
    stations.groupby(["state_name", "city_name"])
    .agg(
        total_stations=("station_id", "nunique")
    )
    .sort_values("total_stations", ascending=False)
)

print(city_report.head(20))

# 3. Parameter-wise station availability
print("\n--- PARAMETER COVERAGE ---")

parameter_report = (
    mapping.groupby("parameter_name")
    .agg(
        total_stations=("station_id", "nunique")
    )
    .sort_values("total_stations", ascending=False)
)

parameter_report["coverage_percentage"] = (
    parameter_report["total_stations"]
    / stations["station_id"].nunique()
    * 100
)

print(parameter_report.round(2))

# 4. Source-wise station coverage
print("\n--- SOURCE COVERAGE ---")

print(
    stations.groupby("source")
    .agg(
        total_stations=("station_id", "nunique"),
        total_cities=("city_name", "nunique")
    )
)

# 5. Export reports
output = "data/processed/"

state_report.to_csv(output + "state_coverage.csv")
city_report.to_csv(output + "city_coverage.csv")
parameter_report.to_csv(output + "parameter_coverage.csv")

print("\nAll coverage reports saved successfully!")
