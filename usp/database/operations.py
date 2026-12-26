
from pathlib import Path

from usp.database.connection import DATABASE_PATH, get_connection


# ==========================================
# 1. CREATE TARGET
# ==========================================

def create_target(
    name: str,
    target_type: str,
    identifier: str,
    description: str | None = None,
    authorization_status: str = "pending",
    authorization_notes: str | None = None,
    database_path: str | Path = DATABASE_PATH
) -> int:
    """
    Register a new target in the USP database.

    Returns the ID of the newly created target.
    """

    connection = get_connection(database_path)

    try:
        cursor = connection.execute(
            """
            INSERT INTO targets (
                name,
                target_type,
                identifier,
                description,
                authorization_status,
                authorization_notes
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                name,
                target_type,
                identifier,
                description,
                authorization_status,
                authorization_notes
            )
        )

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()

# ==========================================
# 2. READ ONE TARGET
# ==========================================

def get_target(
    target_id: int,
    database_path: str | Path = DATABASE_PATH
) -> dict | None:
    """
    Retrieve a target using its ID.

    Returns a dictionary or None if not found.
    """

    connection = get_connection(database_path)

    try:
        row = connection.execute(
            """
            SELECT *
            FROM targets
            WHERE target_id = ?
            """,
            (target_id,)
        ).fetchone()

        return dict(row) if row else None

    finally:
        connection.close()


# ==========================================
# 3. READ ALL TARGETS
# ==========================================

def get_all_targets(
    database_path: str | Path = DATABASE_PATH
) -> list[dict]:
    """
    Retrieve all registered targets.
    """

    connection = get_connection(database_path)

    try:
        rows = connection.execute(
            """
            SELECT *
            FROM targets
            ORDER BY target_id DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


# ==========================================
# 4. UPDATE TARGET
# ==========================================

def update_target(
    target_id: int,
    name: str,
    target_type: str,
    identifier: str,
    description: str | None = None,
    authorization_status: str = "pending",
    authorization_notes: str | None = None,
    database_path: str | Path = DATABASE_PATH
) -> bool:
    """
    Update an existing target.

    Returns True if a target was updated.
    """

    connection = get_connection(database_path)

    try:
        cursor = connection.execute(
            """
            UPDATE targets
            SET
                name = ?,
                target_type = ?,
                identifier = ?,
                description = ?,
                authorization_status = ?,
                authorization_notes = ?,
                updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
            WHERE target_id = ?
            """,
            (
                name,
                target_type,
                identifier,
                description,
                authorization_status,
                authorization_notes,
                target_id
            )
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


# ==========================================
# 5. DELETE TARGET
# ==========================================

def delete_target(
    target_id: int,
    database_path: str | Path = DATABASE_PATH
) -> bool:
    """
    Delete a target if it exists and has no assessments.

    Returns True if deleted, otherwise False.

    SQLite will reject deletion if assessments reference
    this target because of the foreign key restriction.
    """

    connection = get_connection(database_path)

    try:
        cursor = connection.execute(
            """
            DELETE FROM targets
            WHERE target_id = ?
            """,
            (target_id,)
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()
