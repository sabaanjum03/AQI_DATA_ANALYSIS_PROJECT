
from fastapi import APIRouter, Depends, HTTPException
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
