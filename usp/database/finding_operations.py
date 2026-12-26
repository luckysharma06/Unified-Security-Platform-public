
from pathlib import Path

from usp.database.connection import DATABASE_PATH, get_connection


# Allowed finding severity levels
VALID_SEVERITIES = {
    "Critical",
    "High",
    "Medium",
    "Low",
    "Informational"
}


# Allowed finding statuses
VALID_FINDING_STATUSES = {
    "Open",
    "In Progress",
    "Resolved",
    "False Positive",
    "Accepted Risk"
}


# =================================================
# 1. CREATE FINDING
# =================================================

def create_finding(
    assessment_id: int,
    source: str,
    title: str,
    severity: str,
    affected_asset: str | None = None,
    external_id: str | None = None,
    description: str | None = None,
    evidence: str | None = None,
    recommendation: str | None = None,
    detected_at: str | None = None,
    database_path: str | Path = DATABASE_PATH
) -> int:
    """
    Create a new security finding.

    Returns the newly generated finding ID.
    """

    if assessment_id <= 0:
        raise ValueError("Assessment ID must be positive.")

    if not source.strip():
        raise ValueError("Finding source cannot be empty.")

    if not title.strip():
        raise ValueError("Finding title cannot be empty.")

    if severity not in VALID_SEVERITIES:
        raise ValueError(f"Invalid severity: {severity}")

    connection = get_connection(database_path)

    try:
        cursor = connection.execute(
            """
            INSERT INTO findings (
                assessment_id,
                source,
                external_id,
                affected_asset,
                title,
                severity,
                description,
                evidence,
                recommendation,
                detected_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                assessment_id,
                source.strip(),
                external_id,
                affected_asset,
                title.strip(),
                severity,
                description,
                evidence,
                recommendation,
                detected_at
            )
        )

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()


# =================================================
# 2. GET ONE FINDING
# =================================================

def get_finding(
    finding_id: int,
    database_path: str | Path = DATABASE_PATH
) -> dict | None:
    """
    Retrieve one finding with its assessment
    and target information.
    """

    connection = get_connection(database_path)

    try:
        row = connection.execute(
            """
            SELECT
                f.*,
                a.assessment_type,
                a.target_id,
                t.name AS target_name

            FROM findings AS f

            INNER JOIN assessments AS a
                ON f.assessment_id = a.assessment_id

            INNER JOIN targets AS t
                ON a.target_id = t.target_id

            WHERE f.finding_id = ?
            """,
            (finding_id,)
        ).fetchone()

        return dict(row) if row else None

    finally:
        connection.close()


# =================================================
# 3. GET ALL FINDINGS
# =================================================

def get_all_findings(
    database_path: str | Path = DATABASE_PATH
) -> list[dict]:
    """
    Retrieve all findings with target information.
    """

    connection = get_connection(database_path)

    try:
        rows = connection.execute(
            """
            SELECT
                f.*,
                a.assessment_type,
                a.target_id,
                t.name AS target_name

            FROM findings AS f

            INNER JOIN assessments AS a
                ON f.assessment_id = a.assessment_id

            INNER JOIN targets AS t
                ON a.target_id = t.target_id

            ORDER BY f.finding_id DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


# =================================================
# 4. GET FINDINGS FOR ONE ASSESSMENT
# =================================================

def get_findings_for_assessment(
    assessment_id: int,
    database_path: str | Path = DATABASE_PATH
) -> list[dict]:
    """
    Retrieve all findings belonging to one assessment.
    """

    connection = get_connection(database_path)

    try:
        rows = connection.execute(
            """
            SELECT *
            FROM findings
            WHERE assessment_id = ?
            ORDER BY finding_id DESC
            """,
            (assessment_id,)
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


# =================================================
# 5. UPDATE FINDING STATUS
# =================================================

def update_finding_status(
    finding_id: int,
    status: str,
    database_path: str | Path = DATABASE_PATH
) -> bool:
    """
    Update the status of an existing finding.

    Returns True if the record was updated.
    """

    if status not in VALID_FINDING_STATUSES:
        raise ValueError(f"Invalid finding status: {status}")

    connection = get_connection(database_path)

    try:
        cursor = connection.execute(
            """
            UPDATE findings

            SET
                status = ?,
                updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now')

            WHERE finding_id = ?
            """,
            (status, finding_id)
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()
