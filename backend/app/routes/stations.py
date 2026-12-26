
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from backend.app.database import get_db

router = APIRouter(
    prefix="/api/stations",
    tags=["Stations"]
)


@router.get("/")
def get_stations(db: Session = Depends(get_db)):
    query = text("""
        SELECT
            station_id,
            station_name,
            city_id,
            latitude,
            longitude,
            source
        FROM stations
        ORDER BY station_id
    """)

    result = db.execute(query).mappings().all()

    return [dict(row) for row in result]
