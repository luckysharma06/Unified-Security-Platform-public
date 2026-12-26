
from pathlib import Path

from usp.database.connection import DATABASE_PATH, get_connection


# ==========================================
# 1. GET DASHBOARD SUMMARY
# ==========================================

def get_dashboard_summary(
    database_path: str | Path = DATABASE_PATH
) -> dict:
    """
    Retrieve the main statistics displayed on the dashboard.
    """

    connection = get_connection(database_path)

    try:

        total_targets = connection.execute(
            "SELECT COUNT(*) AS total FROM targets"
        ).fetchone()["total"]

        total_assessments = connection.execute(
            "SELECT COUNT(*) AS total FROM assessments"
        ).fetchone()["total"]

        open_findings = connection.execute(
            """
            SELECT COUNT(*) AS total
            FROM findings
            WHERE status = 'Open'
            """
        ).fetchone()["total"]

        critical_findings = connection.execute(
            """
            SELECT COUNT(*) AS total
            FROM findings
            WHERE severity = 'Critical'
            """
        ).fetchone()["total"]

        return {
            "total_targets": total_targets,
            "total_assessments": total_assessments,
            "open_findings": open_findings,
            "critical_findings": critical_findings
        }

    finally:
        connection.close()


# ==========================================
# 2. GET FINDINGS BY SEVERITY
# ==========================================

def get_findings_by_severity(
    database_path: str | Path = DATABASE_PATH
) -> dict:
    """
    Count findings in each severity category.
    """

    connection = get_connection(database_path)

    try:

        rows = connection.execute(
            """
            SELECT
                severity,
                COUNT(*) AS total

            FROM findings

            GROUP BY severity
            """
        ).fetchall()

        return {
            row["severity"]: row["total"]
            for row in rows
        }

    finally:
        connection.close()


# ==========================================
# 3. GET RECENT ASSESSMENTS
# ==========================================

def get_recent_assessments(
    limit: int = 5,
    database_path: str | Path = DATABASE_PATH
) -> list[dict]:
    """
    Retrieve the most recent assessment records
    along with their target names.
    """

    if isinstance(limit, bool) or not isinstance(limit, int):
        raise ValueError("Limit must be an integer.")

    if limit < 1:
        raise ValueError("Limit must be greater than zero.")

    connection = get_connection(database_path)

    try:

        rows = connection.execute(
            """
            SELECT
                a.assessment_id,
                a.assessment_type,
                a.status,
                a.tool_name,
                a.created_at,
                t.name AS target_name

            FROM assessments AS a

            INNER JOIN targets AS t
                ON a.target_id = t.target_id

            ORDER BY
                a.created_at DESC,
                a.assessment_id DESC

            LIMIT ?
            """,
            (limit,)
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()
