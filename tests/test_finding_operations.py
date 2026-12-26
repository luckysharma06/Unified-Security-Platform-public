
import sqlite3
import tempfile
import unittest

from pathlib import Path

from usp.database.connection import get_connection
from usp.database.schema import initialize_database

from usp.database.operations import create_target

from usp.database.assessment_operations import create_assessment

from usp.database.finding_operations import (
    create_finding,
    get_finding,
    get_all_findings,
    get_findings_for_assessment,
    update_finding_status
)


class TestFindingOperations(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.database_path = (
            Path(self.temp_dir.name) / "test_usp.db"
        )

        initialize_database(self.database_path)

        self.target_id = create_target(
            name="USP Test Logs",
            target_type="log_source",
            identifier="test.log",
            database_path=self.database_path
        )

        self.assessment_id = create_assessment(
            target_id=self.target_id,
            assessment_type="log_analysis",
            database_path=self.database_path
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_create_finding(self):

        finding_id = create_finding(
            assessment_id=self.assessment_id,
            source="USP Log Analyzer",
            title="Multiple Failed Login Attempts",
            severity="High",
            affected_asset="Local Test System",
            description="Several failed login attempts detected.",
            evidence="Five failed login records.",
            recommendation="Review authentication activity.",
            database_path=self.database_path
        )

        finding = get_finding(
            finding_id,
            self.database_path
        )

        self.assertIsNotNone(finding)

        self.assertEqual(
            finding["title"],
            "Multiple Failed Login Attempts"
        )

        self.assertEqual(
            finding["severity"],
            "High"
        )

        self.assertEqual(
            finding["target_name"],
            "USP Test Logs"
        )

    def test_get_all_findings(self):

        for number in range(2):

            create_finding(
                self.assessment_id,
                "USP Log Analyzer",
                f"Test Finding {number}",
                "Medium",
                database_path=self.database_path
            )

        findings = get_all_findings(self.database_path)

        self.assertEqual(len(findings), 2)

    def test_get_findings_for_assessment(self):

        create_finding(
            self.assessment_id,
            "USP Log Analyzer",
            "Finding One",
            "Low",
            database_path=self.database_path
        )

        findings = get_findings_for_assessment(
            self.assessment_id,
            self.database_path
        )

        self.assertEqual(len(findings), 1)

    def test_update_finding_status(self):

        finding_id = create_finding(
            self.assessment_id,
            "USP Log Analyzer",
            "Test Finding",
            "High",
            database_path=self.database_path
        )

        updated = update_finding_status(
            finding_id,
            "Resolved",
            self.database_path
        )

        finding = get_finding(
            finding_id,
            self.database_path
        )

        self.assertTrue(updated)

        self.assertEqual(
            finding["status"],
            "Resolved"
        )

    def test_invalid_severity_rejected(self):

        with self.assertRaises(ValueError):

            create_finding(
                self.assessment_id,
                "USP Log Analyzer",
                "Invalid Finding",
                "Extreme",
                database_path=self.database_path
            )

    def test_invalid_finding_status_rejected(self):

        with self.assertRaises(ValueError):

            update_finding_status(
                1,
                "Unknown",
                self.database_path
            )

    def test_nonexistent_assessment_rejected(self):

        with self.assertRaises(sqlite3.IntegrityError):

            create_finding(
                assessment_id=999,
                source="USP",
                title="Test Finding",
                severity="High",
                database_path=self.database_path
            )


if __name__ == "__main__":
    unittest.main()
