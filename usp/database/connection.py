
import sqlite3
from pathlib import Path


# Find the main USP project directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Default database location
DATABASE_PATH = PROJECT_ROOT / "data" / "usp.db"


def get_connection(database_path: str | Path = DATABASE_PATH) -> sqlite3.Connection:
    """
    Create and return an SQLite database connection.

    The function:
    1. Creates the database directory if necessary.
    2. Opens the SQLite database.
    3. Enables dictionary-like access to database rows.
    4. Enables foreign key enforcement.
    """

    # Support an in-memory database for testing
    if str(database_path) == ":memory:":
        connection = sqlite3.connect(":memory:")

    else:
        database_file = Path(database_path)

        # Ensure the database directory exists
        database_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        connection = sqlite3.connect(database_file)

    # Allow accessing columns by their names
    connection.row_factory = sqlite3.Row

    # Enable foreign key enforcement
    connection.execute("PRAGMA foreign_keys = ON")

    return connection
