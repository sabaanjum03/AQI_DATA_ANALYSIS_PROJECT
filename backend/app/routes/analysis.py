
from fastapi import APIRouter, HTTPException
from sqlalchemy import text
from backend.app.database import engine

router = APIRouter(
    prefix="/api/analysis",
    tags=["City Analysis"]
)


@router.get("/city-wise")
def city_wise_analysis():

    query = text("""
        SELECT
            c.city_id,
            c.city_name,
            p.parameter_name,
            p.unit,
            ROUND(AVG(m.value)::numeric, 2) AS average_value,
            ROUND(MAX(m.value)::numeric, 2) AS maximum_value,
            ROUND(MIN(m.value)::numeric, 2) AS minimum_value,
            COUNT(*) AS total_records

        FROM measurements m

        JOIN stations s
            ON m.station_id = s.station_id

        JOIN cities c
            ON s.city_id = c.city_id

        JOIN pollutants p
            ON m.pollutant_id = p.pollutant_id

        WHERE m.value IS NOT NULL

        GROUP BY
            c.city_id,
            c.city_name,
            p.parameter_name,
            p.unit

        ORDER BY c.city_name, p.parameter_name
    """)

    try:
        with engine.connect() as connection:
            result = connection.execute(query)
            return [dict(row) for row in result.mappings().all()]

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
