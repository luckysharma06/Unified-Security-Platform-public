
import sqlite3
import tempfile
import unittest

from pathlib import Path

from usp.database.connection import get_connection
from usp.database.schema import initialize_database

from usp.database.operations import (
    create_target,
    get_target,
    get_all_targets,
    update_target,
    delete_target
)


class TestTargetOperations(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

        self.database_path = (
            Path(self.temp_dir.name) / "test_usp.db"
        )

        initialize_database(self.database_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_create_target(self):

        target_id = create_target(
            name="Sample Security Logs",
            target_type="log_source",
            identifier="sample.log",
            database_path=self.database_path
        )

        self.assertIsInstance(target_id, int)

        target = get_target(
            target_id,
            self.database_path
        )

        self.assertEqual(
            target["name"],
            "Sample Security Logs"
        )

    def test_get_all_targets(self):

        create_target(
            "Target One",
            "log_source",
            "one.log",
            database_path=self.database_path
        )

        create_target(
            "Target Two",
            "website",
            "localhost:3000",
            database_path=self.database_path
        )

        targets = get_all_targets(self.database_path)

        self.assertEqual(len(targets), 2)

    def test_update_target(self):

        target_id = create_target(
            "Old Name",
            "log_source",
            "old.log",
            database_path=self.database_path
        )

        updated = update_target(
            target_id,
            name="Updated Name",
            target_type="log_source",
            identifier="updated.log",
            description="Updated target",
            database_path=self.database_path
        )

        target = get_target(
            target_id,
            self.database_path
        )

        self.assertTrue(updated)

        self.assertEqual(
            target["name"],
            "Updated Name"
        )

    def test_delete_target(self):

        target_id = create_target(
            "Temporary Target",
            "log_source",
            "temporary.log",
            database_path=self.database_path
        )

        deleted = delete_target(
            target_id,
            self.database_path
        )

        self.assertTrue(deleted)

        self.assertIsNone(
            get_target(
                target_id,
                self.database_path
            )
        )

    def test_delete_target_with_assessment_rejected(self):

        target_id = create_target(
            "Protected Target",
            "log_source",
            "protected.log",
            database_path=self.database_path
        )

        connection = get_connection(self.database_path)

        try:
            connection.execute(
                """
                INSERT INTO assessments (
                    target_id,
                    assessment_type
                )
                VALUES (?, ?)
                """,
                (target_id, "log_analysis")
            )

            connection.commit()

        finally:
            connection.close()

        with self.assertRaises(sqlite3.IntegrityError):
            delete_target(
                target_id,
                self.database_path
            )


if __name__ == "__main__":
    unittest.main()
