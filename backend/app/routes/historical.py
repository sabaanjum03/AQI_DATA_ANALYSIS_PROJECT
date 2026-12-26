
from fastapi import APIRouter, Depends, HTTPException, Query
from datetime import date
from sqlalchemy.orm import Session
from sqlalchemy import text

from backend.app.database import get_db

router = APIRouter(
    prefix="/api/historical",
    tags=["Historical Analysis"]
)


# 1. Overall historical summary
@router.get("/summary")
def historical_summary(db: Session = Depends(get_db)):

    query = text("""
        SELECT
            COUNT(*) AS total_records,
            COUNT(DISTINCT station_id) AS total_stations,
            COUNT(DISTINCT pollutant_id) AS total_pollutants,
            MIN(collected_at) AS first_date,
            MAX(collected_at) AS last_date,
            ROUND(AVG(value)::numeric, 2) AS overall_average
        FROM measurements
    """)

    result = db.execute(query).mappings().first()

    return dict(result)


# 2. City-wise historical analysis
@router.get("/city/{city_name}")
def city_historical_analysis(
    city_name: str,
    db: Session = Depends(get_db)
):

    query = text("""
        SELECT
            c.city_name,
            EXTRACT(YEAR FROM m.collected_at)::INTEGER AS year,
            p.parameter_name,
            p.unit,
            COUNT(*) AS total_records,
            ROUND(AVG(m.value)::numeric, 2) AS avg_value,
            ROUND(MIN(m.value)::numeric, 2) AS min_value,
            ROUND(MAX(m.value)::numeric, 2) AS max_value

        FROM measurements m

        JOIN stations s
            ON m.station_id = s.station_id

        JOIN cities c
            ON s.city_id = c.city_id

        JOIN pollutants p
            ON m.pollutant_id = p.pollutant_id

        WHERE LOWER(c.city_name) = LOWER(:city_name)

        GROUP BY
            c.city_name,
            EXTRACT(YEAR FROM m.collected_at),
            p.parameter_name,
            p.unit

        ORDER BY year, p.parameter_name
    """)

    result = db.execute(
        query,
        {"city_name": city_name}
    ).mappings().all()

    if not result:
        raise HTTPException(
            status_code=404,
            detail=f"No historical data found for {city_name}"
        )

    return [dict(row) for row in result]


# 3. Year-wise pollution trends across cities
@router.get("/trends")
def historical_trends(db: Session = Depends(get_db)):

    query = text("""
        SELECT
            EXTRACT(YEAR FROM m.collected_at)::INTEGER AS year,
            c.city_name,
            p.parameter_name,
            p.unit,
            COUNT(*) AS total_records,
            ROUND(AVG(m.value)::numeric, 2) AS avg_value

        FROM measurements m

        JOIN stations s
            ON m.station_id = s.station_id

        JOIN cities c
            ON s.city_id = c.city_id

        JOIN pollutants p
            ON m.pollutant_id = p.pollutant_id

        GROUP BY
            EXTRACT(YEAR FROM m.collected_at),
            c.city_name,
            p.parameter_name,
            p.unit

        ORDER BY year, c.city_name, p.parameter_name
    """)

    result = db.execute(query).mappings().all()

    return [dict(row) for row in result]


# 4. Individual station historical analysis
@router.get("/station/{station_id}")
def station_historical_analysis(
    station_id: str,
    db: Session = Depends(get_db)
):

    query = text("""
        SELECT
            s.station_id,
            s.station_name,
            c.city_name,
            p.parameter_name,
            p.unit,
            DATE_TRUNC('month', m.collected_at)::DATE AS period,
            COUNT(*) AS total_records,
            ROUND(AVG(m.value)::numeric, 2) AS avg_value,
            ROUND(MIN(m.value)::numeric, 2) AS min_value,
            ROUND(MAX(m.value)::numeric, 2) AS max_value

        FROM measurements m

        JOIN stations s
            ON m.station_id = s.station_id

        JOIN cities c
            ON s.city_id = c.city_id

        JOIN pollutants p
            ON m.pollutant_id = p.pollutant_id

        WHERE m.station_id = :station_id

        GROUP BY
            s.station_id,
            s.station_name,
            c.city_name,
            p.parameter_name,
            p.unit,
            DATE_TRUNC('month', m.collected_at)

        ORDER BY period, p.parameter_name
    """)

    result = db.execute(
        query,
        {"station_id": station_id}
    ).mappings().all()

    if not result:
        raise HTTPException(
            status_code=404,
            detail=f"No historical data found for station {station_id}"
        )

    return [dict(row) for row in result]


# 5. Monthly historical pollution trends
@router.get("/monthly-trends")
def monthly_historical_trends(
    city_name: str | None = Query(default=None),
    pollutant: str | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    db: Session = Depends(get_db)
):

    # Treat empty values and "All" as no filter
    city_name = (
        None
        if city_name is None or city_name.strip().lower() in ("", "all")
        else city_name.strip()
    )

    pollutant = (
        None
        if pollutant is None or pollutant.strip().lower() in ("", "all")
        else pollutant.strip()
    )

    # Validate date range
    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="Start date cannot be after end date"
        )

    query = text("""
        SELECT
            DATE_TRUNC('month', m.collected_at)::DATE AS month,
            c.city_name,
            p.parameter_name,
            p.unit,
            COUNT(*) AS total_records,
            ROUND(AVG(m.value)::numeric, 2) AS avg_value,
            ROUND(MIN(m.value)::numeric, 2) AS min_value,
            ROUND(MAX(m.value)::numeric, 2) AS max_value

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
                OR LOWER(p.parameter_name) = LOWER(CAST(:pollutant AS VARCHAR))
            )

            AND
            (
                CAST(:start_date AS DATE) IS NULL
                OR m.collected_at >= CAST(:start_date AS DATE)
            )

            AND
            (
                CAST(:end_date AS DATE) IS NULL
                OR m.collected_at < CAST(:end_date AS DATE) + INTERVAL '1 day'
            )

        GROUP BY
            DATE_TRUNC('month', m.collected_at),
            c.city_name,
            p.parameter_name,
            p.unit

        ORDER BY
            month,
            c.city_name,
            p.parameter_name
    """)

    result = db.execute(
        query,
        {
            "city_name": city_name,
            "pollutant": pollutant,
            "start_date": start_date,
            "end_date": end_date
        }
    ).mappings().all()

    if not result:
        raise HTTPException(
            status_code=404,
            detail="No historical data found for selected filters"
        )

    return [dict(row) for row in result]
