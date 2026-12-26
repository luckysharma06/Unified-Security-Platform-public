
from pathlib import Path

from usp.database.connection import DATABASE_PATH, get_connection


# Valid assessment statuses
VALID_STATUSES = {
    "queued",
    "running",
    "completed",
    "failed",
    "cancelled"
}


# ==========================================
# 1. CREATE ASSESSMENT
# ==========================================

def create_assessment(
    target_id: int,
    assessment_type: str,
    tool_name: str | None = None,
    input_name: str | None = None,
    database_path: str | Path = DATABASE_PATH
) -> int:
    """
    Create a new assessment for an existing target.

    New assessments start with queued status.

    Returns the newly generated assessment ID.
    """

    if not assessment_type.strip():
        raise ValueError("Assessment type cannot be empty.")

    if target_id <= 0:
        raise ValueError("Target ID must be a positive integer.")

    connection = get_connection(database_path)

    try:
        cursor = connection.execute(
            """
            INSERT INTO assessments (
                target_id,
                assessment_type,
                tool_name,
                status,
                input_name
            )
            VALUES (?, ?, ?, 'queued', ?)
            """,
            (
                target_id,
                assessment_type.strip(),
                tool_name,
                input_name
            )
        )

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()


# ==========================================
# 2. GET ONE ASSESSMENT
# ==========================================

def get_assessment(
    assessment_id: int,
    database_path: str | Path = DATABASE_PATH
) -> dict | None:
    """
    Retrieve one assessment with its target information.
    """

    connection = get_connection(database_path)

    try:
        row = connection.execute(
            """
            SELECT
                a.*,
                t.name AS target_name,
                t.target_type,
                t.identifier AS target_identifier

            FROM assessments AS a

            INNER JOIN targets AS t
                ON a.target_id = t.target_id

            WHERE a.assessment_id = ?
            """,
            (assessment_id,)
        ).fetchone()

        return dict(row) if row else None

    finally:
        connection.close()


# ==========================================
# 3. GET ALL ASSESSMENTS
# ==========================================

def get_all_assessments(
    database_path: str | Path = DATABASE_PATH
) -> list[dict]:
    """
    Retrieve all assessments with their target information.
    """

    connection = get_connection(database_path)

    try:
        rows = connection.execute(
            """
            SELECT
                a.*,
                t.name AS target_name,
                t.target_type

            FROM assessments AS a

            INNER JOIN targets AS t
                ON a.target_id = t.target_id

            ORDER BY a.assessment_id DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


# ==========================================
# 4. GET ASSESSMENTS FOR ONE TARGET
# ==========================================

def get_assessments_for_target(
    target_id: int,
    database_path: str | Path = DATABASE_PATH
) -> list[dict]:
    """
    Retrieve all assessments belonging to one target.
    """

    connection = get_connection(database_path)

    try:
        rows = connection.execute(
            """
            SELECT *
            FROM assessments
            WHERE target_id = ?
            ORDER BY assessment_id DESC
            """,
            (target_id,)
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


# ==========================================
# 5. UPDATE ASSESSMENT STATUS
# ==========================================

def update_assessment_status(
    assessment_id: int,
    status: str,
    summary: str | None = None,
    error_message: str | None = None,
    database_path: str | Path = DATABASE_PATH
) -> bool:
    """
    Update assessment status and timestamps.

    Running assessments receive a started_at timestamp.

    Completed, failed, and cancelled assessments receive
    a completed_at timestamp.

    Returns True if an assessment was updated.
    """

    if status not in VALID_STATUSES:
        raise ValueError(
            f"Invalid assessment status: {status}"
        )

    connection = get_connection(database_path)

    try:
        cursor = connection.execute(
            """
            UPDATE assessments

            SET
                status = ?,

                started_at = CASE
                    WHEN ? = 'running' AND started_at IS NULL
                    THEN strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
                    ELSE started_at
                END,

                completed_at = CASE
                    WHEN ? IN ('completed', 'failed', 'cancelled')
                    THEN strftime('%Y-%m-%dT%H:%M:%fZ', 'now')

                    WHEN ? IN ('queued', 'running')
                    THEN NULL

                    ELSE completed_at
                END,

                summary = ?,
                error_message = ?

            WHERE assessment_id = ?
            """,
            (
                status,
                status,
                status,
                status,
                summary,
                error_message,
                assessment_id
            )
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()
