
import sqlite3
import tempfile
import unittest

from pathlib import Path

from usp.database.schema import initialize_database
from usp.database.connection import get_connection


class TestDatabaseSchema(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

        self.database_path = (
            Path(self.temp_dir.name) / "usp_test.db"
        )

        initialize_database(self.database_path)

        self.connection = get_connection(self.database_path)

    def tearDown(self):
        self.connection.close()
        self.temp_dir.cleanup()

    def test_all_tables_created(self):

        tables = self.connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            """
        ).fetchall()

        table_names = {row["name"] for row in tables}

        self.assertTrue(
            {"targets", "assessments", "findings"}.issubset(
                table_names
            )
        )

    def test_invalid_target_type_rejected(self):

        with self.assertRaises(sqlite3.IntegrityError):

            self.connection.execute(
                """
                INSERT INTO targets
                (name, target_type, identifier)
                VALUES (?, ?, ?)
                """,
                ("Test Target", "invalid_type", "test")
            )

    def test_assessment_requires_existing_target(self):

        with self.assertRaises(sqlite3.IntegrityError):

            self.connection.execute(
                """
                INSERT INTO assessments
                (target_id, assessment_type)
                VALUES (?, ?)
                """,
                (999, "log_analysis")
            )

    def test_invalid_finding_severity_rejected(self):

        self.connection.execute(
            """
            INSERT INTO targets
            (name, target_type, identifier)
            VALUES (?, ?, ?)
            """,
            ("Test Target", "log_source", "sample.log")
        )

        self.connection.execute(
            """
            INSERT INTO assessments
            (target_id, assessment_type)
            VALUES (?, ?)
            """,
            (1, "log_analysis")
        )

        with self.assertRaises(sqlite3.IntegrityError):

            self.connection.execute(
                """
                INSERT INTO findings
                (assessment_id, source, title, severity)
                VALUES (?, ?, ?, ?)
                """,
                (1, "USP", "Test Finding", "Extreme")
            )


if __name__ == "__main__":
    unittest.main()
