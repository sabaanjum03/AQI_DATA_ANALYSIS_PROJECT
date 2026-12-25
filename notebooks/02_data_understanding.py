
import pandas as pd

# Load collected data
df = pd.read_csv(
    "data/raw/delhi_pm25_nov_2024.csv"
)

# 1. Dataset shape
print("\n--- DATASET SHAPE ---")
print(df.shape)

# 2. Column names
print("\n--- COLUMN NAMES ---")
print(df.columns.tolist())

# 3. First 10 records
print("\n--- FIRST 10 RECORDS ---")
print(df.head(10))

# 4. Data types
print("\n--- DATA TYPES ---")
print(df.dtypes)

# 5. Missing values
print("\n--- MISSING VALUES ---")
print(df.isnull().sum())

# 6. Duplicate records
print("\n--- DUPLICATES ---")
print(df.duplicated().sum())

# 7. Unique monitoring stations
print("\n--- UNIQUE STATIONS ---")
print(df["station_id"].nunique())

# 8. Unique pollutants
print("\n--- POLLUTANTS ---")
print(df["parameter_name"].unique())

# 9. Statistical summary
print("\n--- STATISTICAL SUMMARY ---")
print(df.describe())

# 10. Check all column information
print("\n--- COMPLETE INFORMATION ---")
df.info()
