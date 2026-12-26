
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from backend.app.database import get_db

router = APIRouter(
    prefix="/api/pollutants",
    tags=["Pollutants"]
)


@router.get("/")
def get_pollutants(db: Session = Depends(get_db)):
    query = text("""
        SELECT
            pollutant_id,
            parameter_name,
            unit
        FROM pollutants
        ORDER BY parameter_name
    """)

    result = db.execute(query).mappings().all()

    return [dict(row) for row in result]
