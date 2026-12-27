
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text

from backend.app.database import get_db

router = APIRouter(
    prefix="/api/analysis",
    tags=["Daily Pollution Analysis"]
)


# Indian NAAQS 24-hour reference limits (µg/m³)
REFERENCE_LIMITS = {
    "PM2.5": 60,
    "PM10": 100,
    "NO2": 80,
}


def classify_observation(pollutant, value):
    """
    Compare an individual recorded concentration with
    the pollutant's 24-hour NAAQS reference limit.

    This is an indicative comparison only. It does not
    establish official NAAQS compliance or calculate AQI.
    """

    limit = REFERENCE_LIMITS.get(pollutant)

    if limit is None or value is None:
        return {
            "reference_limit": limit,
            "comparison": "Not available",
            "excess": None,
            "percentage_of_limit": None,
        }

    value = float(value)
    excess = round(value - limit, 2)

    return {
        "reference_limit": limit,
        "comparison": (
            "Above reference limit"
            if value > limit
            else "Within reference limit"
        ),
        "excess": max(excess, 0),
        "percentage_of_limit": round(
            (value / limit) * 100, 2
        ),
    }


# 1. Daily pollutant observations with reference comparison
@router.get("/daily-pollution")
def get_daily_pollution(
    city_name: str | None = Query(default=None),
    pollutant: str | None = Query(default=None),
    station_id: str | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    limit: int = Query(default=1000, ge=1, le=10000),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):

    # Treat empty strings and "All" as no filter
    city_name = (
        None if city_name is None
        or city_name.strip().lower() in ("", "all")
        else city_name.strip()
    )

    pollutant = (
        None if pollutant is None
        or pollutant.strip().lower() in ("", "all")
        else pollutant.strip()
    )

    station_id = (
        None if station_id is None
        or station_id.strip().lower() in ("", "all")
        else station_id.strip()
    )

    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="Start date cannot be after end date"
        )

    if pollutant:
        normalized_pollutant = pollutant.upper().replace(" ", "")

        if normalized_pollutant not in ("PM2.5", "PM10", "NO2"):
            raise HTTPException(
                status_code=400,
                detail="Unsupported pollutant. Use PM2.5, PM10 or NO2."
            )

    query = text("""
        SELECT
            s.station_id,
            s.station_name,
            c.city_name,
            UPPER(TRIM(p.parameter_name)) AS parameter_name,
            p.unit,
            CAST(m.collected_at AS DATE) AS measurement_date,
            ROUND(m.value::numeric, 2) AS concentration

        FROM measurements m

        JOIN stations s
            ON m.station_id = s.station_id

        JOIN cities c
            ON s.city_id = c.city_id

        JOIN pollutants p
            ON m.pollutant_id = p.pollutant_id

        WHERE
            (
                CAST(:city_name AS VARCHAR) IS NULL
                OR LOWER(c.city_name) = LOWER(CAST(:city_name AS VARCHAR))
            )

            AND
            (
                CAST(:pollutant AS VARCHAR) IS NULL
                OR UPPER(TRIM(p.parameter_name)) =
                   UPPER(TRIM(CAST(:pollutant AS VARCHAR)))
            )

            AND
            (
                CAST(:station_id AS VARCHAR) IS NULL
                OR s.station_id = CAST(:station_id AS VARCHAR)
            )

            AND
            (
                CAST(:start_date AS DATE) IS NULL
                OR m.collected_at >= CAST(:start_date AS DATE)
            )

            AND
            (
                CAST(:end_date AS DATE) IS NULL
                OR m.collected_at < CAST(:end_date AS DATE)
                   + INTERVAL '1 day'
            )

            AND UPPER(TRIM(p.parameter_name))
                IN ('PM2.5', 'PM10', 'NO2')

        ORDER BY
            m.collected_at DESC,
            c.city_name,
            p.parameter_name

        LIMIT :limit
        OFFSET :offset
    """)

    params = {
        "city_name": city_name,
        "pollutant": pollutant,
        "station_id": station_id,
        "start_date": start_date,
        "end_date": end_date,
        "limit": limit,
        "offset": offset,
    }

    rows = db.execute(
        query,
        params
    ).mappings().all()

    results = []

    for row in rows:
        item = dict(row)

        concentration = (
            float(item["concentration"])
            if item["concentration"] is not None
            else None
        )

        comparison = classify_observation(
            item["parameter_name"],
            concentration
        )

        item.update(comparison)

        if item["measurement_date"]:
            item["measurement_date"] = (
                item["measurement_date"].isoformat()
            )

        results.append(item)

    if not results:
        return {
            "total_returned": 0,
            "limit": limit,
            "offset": offset,
            "results": [],
            "message": "No observations found for the selected filters."
        }

    return {
        "total_returned": len(results),
        "limit": limit,
        "offset": offset,
        "results": results,
        "message": (
            "Reference comparisons are indicative only. "
            "They do not establish official NAAQS compliance or AQI."
        )
    }


# 2. Daily pollution summary
@router.get("/daily-pollution/summary")
def get_daily_pollution_summary(
    city_name: str | None = Query(default=None),
    pollutant: str | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    db: Session = Depends(get_db),
):

    city_name = (
        None if city_name is None
        or city_name.strip().lower() in ("", "all")
        else city_name.strip()
    )

    pollutant = (
        None if pollutant is None
        or pollutant.strip().lower() in ("", "all")
        else pollutant.strip()
    )

    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="Start date cannot be after end date"
        )

    query = text("""
        SELECT
            UPPER(TRIM(p.parameter_name)) AS parameter_name,
            p.unit,
            COUNT(*) AS total_observations,
            COUNT(DISTINCT s.station_id) AS total_stations,
            COUNT(DISTINCT c.city_id) AS total_cities,
            ROUND(AVG(m.value)::numeric, 2) AS average_concentration,
            ROUND(MIN(m.value)::numeric, 2) AS minimum_concentration,
            ROUND(MAX(m.value)::numeric, 2) AS maximum_concentration,

            COUNT(*) FILTER (
                WHERE
                    (UPPER(TRIM(p.parameter_name)) = 'PM2.5'
                        AND m.value > 60)
                    OR
                    (UPPER(TRIM(p.parameter_name)) = 'PM10'
                        AND m.value > 100)
                    OR
                    (UPPER(TRIM(p.parameter_name)) = 'NO2'
                        AND m.value > 80)
            ) AS above_reference_count

        FROM measurements m

        JOIN stations s
            ON m.station_id = s.station_id

        JOIN cities c
            ON s.city_id = c.city_id

        JOIN pollutants p
            ON m.pollutant_id = p.pollutant_id

        WHERE
            (
                CAST(:city_name AS VARCHAR) IS NULL
                OR LOWER(c.city_name) = LOWER(CAST(:city_name AS VARCHAR))
            )

            AND
            (
                CAST(:pollutant AS VARCHAR) IS NULL
                OR UPPER(TRIM(p.parameter_name)) =
                   UPPER(TRIM(CAST(:pollutant AS VARCHAR)))
            )

            AND
            (
                CAST(:start_date AS DATE) IS NULL
                OR m.collected_at >= CAST(:start_date AS DATE)
            )

            AND
            (
                CAST(:end_date AS DATE) IS NULL
                OR m.collected_at < CAST(:end_date AS DATE)
                   + INTERVAL '1 day'
            )

            AND UPPER(TRIM(p.parameter_name))
                IN ('PM2.5', 'PM10', 'NO2')

        GROUP BY
            UPPER(TRIM(p.parameter_name)),
            p.unit

        ORDER BY parameter_name
    """)

    rows = db.execute(
        query,
        {
            "city_name": city_name,
            "pollutant": pollutant,
            "start_date": start_date,
            "end_date": end_date,
        }
    ).mappings().all()

    return {
        "summary": [dict(row) for row in rows],
        "message": (
            "Reference comparisons are indicative only and "
            "are not official AQI or NAAQS compliance results."
        )
    }
