
import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text, URL


# ============================================================
# 1. PROJECT PATHS
# ============================================================

ROOT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT_DIR / "data" / "raw"
HISTORICAL_DIR = DATA_DIR / "historical"

load_dotenv(ROOT_DIR / ".env")


# ============================================================
# 2. POSTGRESQL CONNECTION
# ============================================================

DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "saba2002")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "aqi360_db")

if not DB_PASSWORD:
    raise ValueError("DB_PASSWORD is missing from your .env file")

DATABASE_URL = URL.create(
    drivername="postgresql+pg8000",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)


# ============================================================
# 3. CSV FILE PATHS
# ============================================================

CSV_FILES = {
    2015: HISTORICAL_DIR / "india_historical_2015.csv",
    2020: HISTORICAL_DIR / "india_historical_2020.csv",
    2024: HISTORICAL_DIR / "india_historical_2024.csv"
}

NOVEMBER_FILE = DATA_DIR / "delhi_pm25_nov_2024.csv"


# ============================================================
# 4. DATABASE PREPARATION
# ============================================================

def prepare_database(conn):

    print("\nPreparing database tables...")

    # Preserve minimum, maximum and observation count
    # alongside the existing measurement value.

    conn.execute(text("""
        ALTER TABLE measurements
        ADD COLUMN IF NOT EXISTS min_value DOUBLE PRECISION
    """))

    conn.execute(text("""
        ALTER TABLE measurements
        ADD COLUMN IF NOT EXISTS max_value DOUBLE PRECISION
    """))

    conn.execute(text("""
        ALTER TABLE measurements
        ADD COLUMN IF NOT EXISTS observation_count INTEGER
    """))

    # Ensure unique city and state combinations

    conn.execute(text("""
        CREATE UNIQUE INDEX IF NOT EXISTS uq_cities_name_state
        ON cities(city_name, state_name)
    """))

    # Prevent duplicate daily measurements

    conn.execute(text("""
        CREATE UNIQUE INDEX IF NOT EXISTS uq_measurement_daily
        ON measurements(station_id, pollutant_id, collected_at)
    """))

    print("Database preparation completed!")


# ============================================================
# 5. LOAD HISTORICAL CSV FILES
# ============================================================

def load_historical_data():

    print("\nLoading historical CSV datasets...")

    dataframes = []

    for year, file_path in CSV_FILES.items():

        if not file_path.exists():
            raise FileNotFoundError(
                f"Dataset not found: {file_path}"
            )

        df = pd.read_csv(file_path)

        df["requested_year"] = year
        df["source"] = file_path.name

        dataframes.append(df)

        print(f"{year}: {len(df)} records loaded")

    historical_df = pd.concat(
        dataframes,
        ignore_index=True
    )

    # Convert date column

    historical_df["period_start"] = pd.to_datetime(
        historical_df["period_start"],
        errors="coerce"
    )

    # Remove invalid dates

    historical_df = historical_df.dropna(
        subset=["period_start"]
    )

    # Convert measurement columns to numeric

    numeric_columns = ["mean", "min", "max", "n"]

    for col in numeric_columns:
        historical_df[col] = pd.to_numeric(
            historical_df[col],
            errors="coerce"
        )

    historical_df = historical_df.dropna(
        subset=[
            "station_id",
            "parameter_name",
            "mean",
            "min",
            "max",
            "n",
            "requested_city",
            "city_name",
            "state_name"
        ]
    )

    # Remove duplicate natural keys within the source data

    historical_df = historical_df.drop_duplicates(
        subset=[
            "station_id",
            "parameter_name",
            "period_start"
        ],
        keep="last"
    )

    print("\nCombined historical dataset:")
    print("Shape:", historical_df.shape)

    print("\nYear-wise records:")
    print(historical_df.groupby("requested_year").size())

    return historical_df


# ============================================================
# 6. INSERT CITIES
# ============================================================

def insert_cities(conn, df):

    print("\nInserting cities...")

    cities_df = df[
        ["city_name", "state_name"]
    ].drop_duplicates()

    insert_query = text("""
        INSERT INTO cities (
            city_name,
            state_name,
            country
        )
        VALUES (
            :city_name,
            :state_name,
            'India'
        )
        ON CONFLICT (city_name, state_name)
        DO NOTHING
    """)

    records = cities_df.to_dict("records")

    if records:
        conn.execute(insert_query, records)

    result = conn.execute(text("""
        SELECT city_id, city_name, state_name
        FROM cities
    """))

    city_lookup = {
        (row.city_name, row.state_name): row.city_id
        for row in result
    }

    print("Unique cities:", len(cities_df))

    return city_lookup


# ============================================================
# 7. INSERT POLLUTANTS
# ============================================================

def insert_pollutants(conn, df):

    print("\nInserting pollutants...")

    pollutants_df = (
        df[["parameter_name", "unit"]]
        .drop_duplicates()
    )

    insert_query = text("""
        INSERT INTO pollutants (
            parameter_name,
            unit
        )
        VALUES (
            :parameter_name,
            :unit
        )
        ON CONFLICT (parameter_name)
        DO UPDATE SET
            unit = EXCLUDED.unit
    """)

    records = pollutants_df.to_dict("records")

    if records:
        conn.execute(insert_query, records)

    result = conn.execute(text("""
        SELECT pollutant_id, parameter_name
        FROM pollutants
    """))

    pollutant_lookup = {
        row.parameter_name: row.pollutant_id
        for row in result
    }

    print("Unique pollutants:", len(pollutants_df))

    return pollutant_lookup


# ============================================================
# 8. INSERT MONITORING STATIONS
# ============================================================

def insert_stations(conn, df, city_lookup):

    print("\nInserting monitoring stations...")

    stations_df = df[
        [
            "station_id",
            "station_name",
            "city_name",
            "state_name",
            "latitude",
            "longitude"
        ]
    ].drop_duplicates(
        subset=["station_id"],
        keep="last"
    )

    station_records = []

    for row in stations_df.itertuples(index=False):

        city_key = (row.city_name, row.state_name)
        city_id = city_lookup[city_key]

        station_records.append({
            "station_id": row.station_id,
            "station_name": row.station_name,
            "city_id": city_id,
            "latitude": float(row.latitude),
            "longitude": float(row.longitude),
            "source": "Historical AQI Data"
        })

    insert_query = text("""
        INSERT INTO stations (
            station_id,
            station_name,
            city_id,
            latitude,
            longitude,
            source
        )
        VALUES (
            :station_id,
            :station_name,
            :city_id,
            :latitude,
            :longitude,
            :source
        )
        ON CONFLICT (station_id)
        DO UPDATE SET
            station_name = EXCLUDED.station_name,
            city_id = EXCLUDED.city_id,
            latitude = EXCLUDED.latitude,
            longitude = EXCLUDED.longitude,
            source = EXCLUDED.source
    """)

    if station_records:
        conn.execute(insert_query, station_records)

    print("Unique stations:", len(station_records))


# ============================================================
# 9. INSERT DAILY MEASUREMENTS
# ============================================================

def insert_measurements(
    conn,
    df,
    pollutant_lookup
):

    print("\nInserting daily measurements...")

    insert_query = text("""
        INSERT INTO measurements (
            station_id,
            pollutant_id,
            collected_at,
            value,
            min_value,
            max_value,
            observation_count,
            source
        )
        VALUES (
            :station_id,
            :pollutant_id,
            :collected_at,
            :value,
            :min_value,
            :max_value,
            :observation_count,
            :source
        )
        ON CONFLICT (
            station_id,
            pollutant_id,
            collected_at
        )
        DO UPDATE SET
            value = EXCLUDED.value,
            min_value = EXCLUDED.min_value,
            max_value = EXCLUDED.max_value,
            observation_count = EXCLUDED.observation_count,
            source = EXCLUDED.source
    """)

    batch_size = 5000
    batch = []

    total = len(df)
    inserted = 0

    for row in df.itertuples(index=False):

        batch.append({
            "station_id": row.station_id,

            "pollutant_id":
                pollutant_lookup[row.parameter_name],

            "collected_at": row.period_start.to_pydatetime(),

            "value": float(row.mean),

            "min_value": float(row.min),

            "max_value": float(row.max),

            "observation_count": int(row.n),

            "source": row.source
        })

        if len(batch) >= batch_size:

            conn.execute(insert_query, batch)

            inserted += len(batch)

            print(
                f"Processed {inserted:,} / {total:,} records"
            )

            batch = []

    # Insert remaining records

    if batch:

        conn.execute(insert_query, batch)

        inserted += len(batch)

    print("\nMeasurement processing completed!")

    print(f"Total processed: {inserted:,}")


# ============================================================
# 10. VERIFY NOVEMBER DATASET
# ============================================================

def inspect_november_dataset():

    print("\nChecking November 2024 dataset...")

    if not NOVEMBER_FILE.exists():

        print("November dataset not found. Skipping.")

        return

    november_df = pd.read_csv(NOVEMBER_FILE)

    print("November records:", len(november_df))

    print("\nPollutant distribution:")

    print(
        november_df["parameter_name"].value_counts()
    )

    print(
        "\nThis dataset is retained separately because "
        "it overlaps with historical 2024 records."
    )


# ============================================================
# 11. DATABASE VERIFICATION
# ============================================================

def verify_database(conn):

    print("\n" + "=" * 50)

    print("FINAL DATABASE SUMMARY")

    print("=" * 50)

    tables = [
        "cities",
        "stations",
        "pollutants",
        "measurements"
    ]

    for table in tables:

        count = conn.execute(
            text(f"SELECT COUNT(*) FROM {table}")
        ).scalar_one()

        print(f"{table}: {count:,} records")

    print("\nYear-wise measurements:")

    result = conn.execute(text("""
        SELECT
            EXTRACT(YEAR FROM collected_at)::INTEGER AS year,
            COUNT(*) AS total_records
        FROM measurements
        GROUP BY year
        ORDER BY year
    """))

    for row in result:

        print(
            f"{row.year}: {row.total_records:,} records"
        )

    print("\nPollutant-wise measurements:")

    result = conn.execute(text("""
        SELECT
            p.parameter_name,
            COUNT(m.measurement_id) AS total_records
        FROM pollutants p
        LEFT JOIN measurements m
            ON p.pollutant_id = m.pollutant_id
        GROUP BY p.parameter_name
        ORDER BY p.parameter_name
    """))

    for row in result:

        print(
            f"{row.parameter_name}: "
            f"{row.total_records:,} records"
        )

    print("\nMissing measurement values:")

    result = conn.execute(text("""
        SELECT COUNT(*)
        FROM measurements
        WHERE value IS NULL
           OR collected_at IS NULL
    """)).scalar_one()

    print("Missing values:", result)


# ============================================================
# 12. MAIN EXECUTION
# ============================================================

def main():

    print("=" * 55)
    print("AQI360 - POSTGRESQL DATA LOADING")
    print("=" * 55)

    try:

        # Test connection

        with engine.connect() as conn:

            result = conn.execute(
                text("SELECT version()")
            )

            print("\nPostgreSQL connected successfully!")

            print(result.scalar())

        # Load CSV files

        historical_df = load_historical_data()

        # Check November data separately

        inspect_november_dataset()

        # Database operations in one transaction

        with engine.begin() as conn:

            prepare_database(conn)

            city_lookup = insert_cities(
                conn,
                historical_df
            )

            pollutant_lookup = insert_pollutants(
                conn,
                historical_df
            )

            insert_stations(
                conn,
                historical_df,
                city_lookup
            )

            insert_measurements(
                conn,
                historical_df,
                pollutant_lookup
            )

            verify_database(conn)

        print("\n" + "=" * 55)

        print("AQI360 DATA LOADING COMPLETED SUCCESSFULLY!")

        print("=" * 55)

    except Exception as e:

        print("\nERROR OCCURRED!")

        print(type(e).__name__, ":", e)

        raise

    finally:

        engine.dispose()


if __name__ == "__main__":

    main()
