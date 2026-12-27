
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import text

from backend.app.database import get_db

router = APIRouter(
    prefix="/api/quality",
    tags=["Data Quality Analysis"]
)


# 1. Overall data quality summary
@router.get("/summary")
def get_quality_summary(
    db: Session = Depends(get_db)
):

    query = text("""
        WITH measurement_stats AS (
            SELECT
                COUNT(*) AS total_records,

                COUNT(*) FILTER (
                    WHERE value IS NULL
                ) AS missing_values,

                COUNT(*) FILTER (
                    WHERE value < 0
                ) AS negative_values

            FROM measurements
        ),

        duplicate_stats AS (
            SELECT
                COALESCE(SUM(record_count - 1), 0)
                    AS duplicate_records

            FROM (
                SELECT COUNT(*) AS record_count

                FROM measurements

                GROUP BY
                    station_id,
                    pollutant_id,
                    collected_at

                HAVING COUNT(*) > 1
            ) duplicates
        ),

        pollutant_limits AS (
            SELECT
                pollutant_id,
                percentile_cont(0.25)
                    WITHIN GROUP (ORDER BY value) AS q1,
                percentile_cont(0.75)
                    WITHIN GROUP (ORDER BY value) AS q3

            FROM measurements

            WHERE value IS NOT NULL
              AND value >= 0

            GROUP BY pollutant_id
        ),

        outlier_stats AS (
            SELECT
                COUNT(*) AS outlier_records

            FROM measurements m

            JOIN pollutant_limits p
                ON m.pollutant_id = p.pollutant_id

            WHERE m.value IS NOT NULL
              AND m.value >= 0
              AND (
                  m.value < p.q1 - 1.5 * (p.q3 - p.q1)
                  OR
                  m.value > p.q3 + 1.5 * (p.q3 - p.q1)
              )
        )

        SELECT
            ms.total_records,
            ms.missing_values,
            ms.negative_values,
            ds.duplicate_records,
            os.outlier_records,

            GREATEST(
                ms.total_records
                - ms.missing_values
                - ms.negative_values,
                0
            ) AS non_missing_nonnegative_records

        FROM measurement_stats ms
        CROSS JOIN duplicate_stats ds
        CROSS JOIN outlier_stats os
    """)

    result = db.execute(query).mappings().first()

    return dict(result)


# 2. Individual data quality issues
@router.get("/issues")
def get_quality_issues(
    issue_type: str = Query(
        default="all",
        pattern="^(all|missing|negative|duplicate|outlier)$"
    ),
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):

    query = text("""
        WITH pollutant_limits AS (
            SELECT
                pollutant_id,

                percentile_cont(0.25)
                    WITHIN GROUP (ORDER BY value) AS q1,

                percentile_cont(0.75)
                    WITHIN GROUP (ORDER BY value) AS q3

            FROM measurements

            WHERE value IS NOT NULL
              AND value >= 0

            GROUP BY pollutant_id
        ),

        classified AS (
            SELECT
                m.station_id,
                s.station_name,
                c.city_name,
                p.parameter_name,
                p.unit,
                m.collected_at,
                m.value,

                CASE
                    WHEN m.value IS NULL
                        THEN 'missing'

                    WHEN m.value < 0
                        THEN 'negative'

                    WHEN COUNT(*) OVER (
                        PARTITION BY
                            m.station_id,
                            m.pollutant_id,
                            m.collected_at
                    ) > 1
                        THEN 'duplicate'

                    WHEN pl.q1 IS NOT NULL
                     AND (
                        m.value < pl.q1
                            - 1.5 * (pl.q3 - pl.q1)
                        OR
                        m.value > pl.q3
                            + 1.5 * (pl.q3 - pl.q1)
                     )
                        THEN 'outlier'

                    ELSE NULL
                END AS issue_type

            FROM measurements m

            LEFT JOIN stations s
                ON m.station_id = s.station_id

            LEFT JOIN cities c
                ON s.city_id = c.city_id

            LEFT JOIN pollutants p
                ON m.pollutant_id = p.pollutant_id

            LEFT JOIN pollutant_limits pl
                ON m.pollutant_id = pl.pollutant_id
        )

        SELECT
            station_id,
            station_name,
            city_name,
            parameter_name,
            unit,
            collected_at,
            value,
            issue_type

        FROM classified

        WHERE issue_type IS NOT NULL
          AND (
              :issue_type = 'all'
              OR issue_type = :issue_type
          )

        ORDER BY collected_at DESC

        LIMIT :limit
        OFFSET :offset
    """)

    rows = db.execute(
        query,
        {
            "issue_type": issue_type,
            "limit": limit,
            "offset": offset
        }
    ).mappings().all()

    results = []

    for row in rows:
        item = dict(row)

        if item["collected_at"]:
            item["collected_at"] = (
                item["collected_at"].isoformat()
            )

        if item["value"] is not None:
            item["value"] = float(item["value"])

        results.append(item)

    return {
        "total_returned": len(results),
        "limit": limit,
        "offset": offset,
        "issue_type": issue_type,
        "results": results
    }
