
import sqlite3
import tempfile
import unittest

from pathlib import Path

from usp.database.connection import get_connection


class TestDatabaseConnection(unittest.TestCase):

    def test_database_file_creation(self):
        """Check whether the database file is created."""

        with tempfile.TemporaryDirectory() as temp_dir:

            database_file = Path(temp_dir) / "nested" / "test.db"

            connection = get_connection(database_file)

            try:
                self.assertTrue(database_file.exists())
                self.assertIsInstance(connection, sqlite3.Connection)

            finally:
                connection.close()

    def test_row_access_by_column_name(self):
        """Check whether database rows support column-name access."""

        connection = get_connection(":memory:")

        try:
            connection.execute(
                "CREATE TABLE sample (id INTEGER PRIMARY KEY, name TEXT)"
            )

            connection.execute(
                "INSERT INTO sample (name) VALUES (?)",
                ("USP",)
            )

            row = connection.execute(
                "SELECT id, name FROM sample"
            ).fetchone()

            self.assertEqual(row["name"], "USP")

        finally:
            connection.close()

    def test_foreign_keys_enabled(self):
        """Check whether SQLite enforces foreign keys."""

        connection = get_connection(":memory:")

        try:
            connection.execute(
                "CREATE TABLE parent (id INTEGER PRIMARY KEY)"
            )

            connection.execute(
                """
                CREATE TABLE child (
                    parent_id INTEGER,
                    FOREIGN KEY (parent_id) REFERENCES parent(id)
                )
                """
            )

            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute(
                    "INSERT INTO child (parent_id) VALUES (?)",
                    (999,)
                )

        finally:
            connection.close()


if __name__ == "__main__":
    unittest.main()
