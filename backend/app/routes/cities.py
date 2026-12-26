
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from backend.app.database import get_db

router = APIRouter(
    prefix="/api/cities",
    tags=["Cities"]
)


@router.get("/")
def get_cities(db: Session = Depends(get_db)):

    query = text("""
        SELECT
            city_id,
            city_name,
            state_name
        FROM cities
        ORDER BY city_name
    """)

    result = db.execute(query)

    return [
        dict(row._mapping)
        for row in result
    ]
