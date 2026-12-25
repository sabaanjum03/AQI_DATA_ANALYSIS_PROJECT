
import pandas as pd
from pathlib import Path

# Project root
BASE_DIR = Path(__file__).resolve().parent.parent

# Dataset locations
files = [
    BASE_DIR / "data/raw/historical/india_historical_2015.csv",
    BASE_DIR / "data/raw/historical/india_historical_2020.csv",
    BASE_DIR / "data/raw/historical/india_historical_2024.csv",
    BASE_DIR / "data/raw/delhi_pm25_nov_2024.csv"
]

for file in files:

    print("\n" + "=" * 60)
    print("FILE:", file.name)
    print("=" * 60)

    if not file.exists():
        print("File not found!")
        continue

    df = pd.read_csv(file)

    print("\nShape:", df.shape)

    print("\nColumns:")
    print(df.columns.tolist())

    print("\nData types:")
    print(df.dtypes)

    print("\nFirst 3 records:")
    print(df.head(3).to_string(index=False))

    print("\nMissing values:")
    print(df.isnull().sum())
