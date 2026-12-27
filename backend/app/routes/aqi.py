
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text

from backend.app.database import get_db

router = APIRouter(
    prefix="/api/aqi",
    tags=["AQI Calculation"]
)


# CPCB concentration and AQI breakpoints
# Format: (concentration_low, concentration_high,
#          aqi_low, aqi_high)

BREAKPOINTS = {
    "PM2.5": [
        (0, 30, 0, 50),
        (30, 60, 50, 100),
        (60, 90, 100, 200),
        (90, 120, 200, 300),
        (120, 250, 300, 400),
        (250, float("inf"), 400, 500),
    ],

    "PM10": [
        (0, 50, 0, 50),
        (50, 100, 50, 100),
        (100, 250, 100, 200),
        (250, 350, 200, 300),
        (350, 430, 300, 400),
        (430, float("inf"), 400, 500),
    ],

    "NO2": [
        (0, 40, 0, 50),
        (40, 80, 50, 100),
        (80, 180, 100, 200),
        (180, 280, 200, 300),
        (280, 400, 300, 400),
        (400, float("inf"), 400, 500),
    ],
}


# AQI category classification
def get_aqi_category(aqi):

    if aqi <= 50:
        return {
            "category": "Good",
            "color": "#00B050",
            "health_message": "Minimal impact."
        }

    elif aqi <= 100:
        return {
            "category": "Satisfactory",
            "color": "#92D050",
            "health_message": "Minor breathing discomfort to sensitive people."
        }

    elif aqi <= 200:
        return {
            "category": "Moderate",
            "color": "#FFFF00",
            "health_message": "Breathing discomfort to sensitive people."
        }

    elif aqi <= 300:
        return {
            "category": "Poor",
            "color": "#FF9900",
            "health_message": "Breathing discomfort to many people."
        }

    elif aqi <= 400:
        return {
            "category": "Very Poor",
            "color": "#FF0000",
            "health_message": "Increased risk of respiratory illness."
        }

    else:
        return {
            "category": "Severe",
            "color": "#800000",
            "health_message": "Health effects may occur even in healthy people."
        }


# Calculate individual pollutant sub-index
def calculate_sub_index(pollutant, concentration):

    if concentration is None or concentration < 0:
        return None

    ranges = BREAKPOINTS.get(pollutant)

    if not ranges:
        return None

    for low, high, index_low, index_high in ranges:

        if low <= concentration <= high:

            if high == float("inf"):
                return 500

            if high == low:
                return index_high

            index = (
                ((index_high - index_low) / (high - low))
                * (concentration - low)
                + index_low
            )

            return round(index)

    return 500


# 1. Get AQI for an individual monitoring station
@router.get("/station/{station_id}")
def calculate_station_aqi(
    station_id: str,
    target_date: date | None = Query(default=None),
    db: Session = Depends(get_db)
):

    # Check station and get its latest available date
    station_query = text("""
        SELECT
            s.station_id,
            s.station_name,
            c.city_name,
            MAX(m.collected_at)::DATE AS latest_date

        FROM stations s

        JOIN cities c
            ON s.city_id = c.city_id

        LEFT JOIN measurements m
            ON s.station_id = m.station_id

        WHERE s.station_id = :station_id

        GROUP BY
            s.station_id,
            s.station_name,
            c.city_name
    """)

    station = db.execute(
        station_query,
        {"station_id": station_id}
    ).mappings().first()

    if not station:
        raise HTTPException(
            status_code=404,
            detail="Monitoring station not found."
        )

    selected_date = target_date or station["latest_date"]

    if selected_date is None:
        raise HTTPException(
            status_code=404,
            detail="No measurement data available for this station."
        )

    # Get daily averages and distinct observation hours
    measurement_query = text("""
        SELECT
            UPPER(TRIM(p.parameter_name)) AS pollutant,
            p.unit,
            ROUND(AVG(m.value)::numeric, 2) AS concentration,
            COUNT(DISTINCT DATE_TRUNC('hour', m.collected_at))
                AS observation_hours,
            COUNT(*) AS total_records

        FROM measurements m

        JOIN pollutants p
            ON m.pollutant_id = p.pollutant_id

        WHERE
            m.station_id = :station_id
            AND CAST(m.collected_at AS DATE) = :target_date
            AND UPPER(TRIM(p.parameter_name))
                IN ('PM2.5', 'PM10', 'NO2')

        GROUP BY
            UPPER(TRIM(p.parameter_name)),
            p.unit

    """)

    measurements = db.execute(
        measurement_query,
        {
            "station_id": station_id,
            "target_date": selected_date
        }
    ).mappings().all()

    if not measurements:
        raise HTTPException(
            status_code=404,
            detail="No pollutant measurements found for this station and date."
        )

    pollutant_results = {}
    valid_sub_indices = {}

    for row in measurements:

        pollutant = row["pollutant"]
        concentration = float(row["concentration"])
        hours = int(row["observation_hours"])

        sub_index = None

        # CPCB requires at least 16 hours of observations
        if hours >= 16:
            sub_index = calculate_sub_index(
                pollutant,
                concentration
            )

            if sub_index is not None:
                valid_sub_indices[pollutant] = sub_index

        pollutant_results[pollutant] = {
            "concentration": concentration,
            "unit": row["unit"],
            "observation_hours": hours,
            "total_records": int(row["total_records"]),
            "sub_index": sub_index,
            "status": (
                "Valid"
                if sub_index is not None
                else "Insufficient observations"
            )
        }

    # At least 3 valid pollutants are required,
    # including PM2.5 or PM10.
    has_particulate_matter = (
        "PM2.5" in valid_sub_indices
        or "PM10" in valid_sub_indices
    )

    enough_pollutants = len(valid_sub_indices) >= 3

    aqi_available = (
        has_particulate_matter
        and enough_pollutants
    )

    if aqi_available:

        final_aqi = max(valid_sub_indices.values())

        category_info = get_aqi_category(final_aqi)

    else:

        final_aqi = None

        category_info = {
            "category": "Insufficient Data",
            "color": "#808080",
            "health_message": (
                "Not enough valid pollutant observations "
                "to calculate overall AQI."
            )
        }

    return {
        "station_id": station["station_id"],
        "station_name": station["station_name"],
        "city_name": station["city_name"],
        "date": selected_date.isoformat(),

        "aqi": final_aqi,
        "aqi_available": aqi_available,

        "category": category_info["category"],
        "color": category_info["color"],
        "health_message": category_info["health_message"],

        "valid_pollutants": len(valid_sub_indices),
        "required_pollutants": 3,

        "pollutant_sub_indices": pollutant_results
    }
