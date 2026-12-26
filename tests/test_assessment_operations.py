
import sqlite3
import tempfile
import unittest

from pathlib import Path

from usp.database.connection import get_connection
from usp.database.schema import initialize_database

from usp.database.operations import create_target

from usp.database.assessment_operations import (
    create_assessment,
    get_assessment,
    get_all_assessments,
    get_assessments_for_target,
    update_assessment_status
)


class TestAssessmentOperations(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.database_path = (
            Path(self.temp_dir.name) / "test_usp.db"
        )

        initialize_database(self.database_path)

        # Create a target for assessment tests
        self.target_id = create_target(
            name="USP Test Target",
            target_type="log_source",
            identifier="test.log",
            database_path=self.database_path
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_create_assessment(self):

        assessment_id = create_assessment(
            target_id=self.target_id,
            assessment_type="log_analysis",
            tool_name="USP Internal Analyzer",
            input_name="test.log",
            database_path=self.database_path
        )

        assessment = get_assessment(
            assessment_id,
            self.database_path
        )

        self.assertIsNotNone(assessment)

        self.assertEqual(
            assessment["status"],
            "queued"
        )

        self.assertEqual(
            assessment["target_name"],
            "USP Test Target"
        )

    def test_assessment_requires_existing_target(self):

        with self.assertRaises(sqlite3.IntegrityError):

            create_assessment(
                target_id=999,
                assessment_type="log_analysis",
                database_path=self.database_path
            )

    def test_get_all_assessments(self):

        create_assessment(
            self.target_id,
            "log_analysis",
            database_path=self.database_path
        )

        create_assessment(
            self.target_id,
            "website_security",
            database_path=self.database_path
        )

        assessments = get_all_assessments(
            self.database_path
        )

        self.assertEqual(len(assessments), 2)

    def test_get_assessments_for_target(self):

        create_assessment(
            self.target_id,
            "log_analysis",
            database_path=self.database_path
        )

        assessments = get_assessments_for_target(
            self.target_id,
            self.database_path
        )

        self.assertEqual(len(assessments), 1)

    def test_update_assessment_status(self):

        assessment_id = create_assessment(
            self.target_id,
            "log_analysis",
            database_path=self.database_path
        )

        running = update_assessment_status(
            assessment_id,
            "running",
            database_path=self.database_path
        )

        self.assertTrue(running)

        assessment = get_assessment(
            assessment_id,
            self.database_path
        )

        self.assertIsNotNone(assessment["started_at"])

        completed = update_assessment_status(
            assessment_id,
            "completed",
            summary="Test assessment completed successfully.",
            database_path=self.database_path
        )

        self.assertTrue(completed)

        assessment = get_assessment(
            assessment_id,
            self.database_path
        )

        self.assertEqual(
            assessment["status"],
            "completed"
        )

        self.assertIsNotNone(assessment["completed_at"])

        self.assertEqual(
            assessment["summary"],
            "Test assessment completed successfully."
        )

    def test_invalid_status_rejected(self):

        with self.assertRaises(ValueError):

            update_assessment_status(
                1,
                "unknown_status",
                database_path=self.database_path
            )


if __name__ == "__main__":
    unittest.main()
