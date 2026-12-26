
import tempfile
import unittest

from pathlib import Path

from usp.database.schema import initialize_database
from usp.database.operations import create_target

from usp.database.assessment_operations import create_assessment

from usp.database.finding_operations import create_finding

from usp.database.dashboard_operations import (
    get_dashboard_summary,
    get_findings_by_severity,
    get_recent_assessments
)


class TestDashboardOperations(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.database_path = (
            Path(self.temp_dir.name) / "test_usp.db"
        )

        initialize_database(self.database_path)

        self.target_id = create_target(
            name="Dashboard Test Target",
            target_type="log_source",
            identifier="dashboard.log",
            database_path=self.database_path
        )

        self.assessment_id = create_assessment(
            target_id=self.target_id,
            assessment_type="log_analysis",
            database_path=self.database_path
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_dashboard_summary(self):

        create_finding(
            self.assessment_id,
            "USP Log Analyzer",
            "Critical Test Finding",
            "Critical",
            database_path=self.database_path
        )

        create_finding(
            self.assessment_id,
            "USP Log Analyzer",
            "High Test Finding",
            "High",
            database_path=self.database_path
        )

        summary = get_dashboard_summary(self.database_path)

        self.assertEqual(summary["total_targets"], 1)
        self.assertEqual(summary["total_assessments"], 1)
        self.assertEqual(summary["open_findings"], 2)
        self.assertEqual(summary["critical_findings"], 1)

    def test_findings_by_severity(self):

        create_finding(
            self.assessment_id,
            "USP",
            "Finding One",
            "High",
            database_path=self.database_path
        )

        create_finding(
            self.assessment_id,
            "USP",
            "Finding Two",
            "High",
            database_path=self.database_path
        )

        create_finding(
            self.assessment_id,
            "USP",
            "Finding Three",
            "Medium",
            database_path=self.database_path
        )

        results = get_findings_by_severity(self.database_path)

        self.assertEqual(results["High"], 2)
        self.assertEqual(results["Medium"], 1)

    def test_recent_assessments(self):

        results = get_recent_assessments(
            database_path=self.database_path
        )

        self.assertEqual(len(results), 1)

        self.assertEqual(
            results[0]["target_name"],
            "Dashboard Test Target"
        )

    def test_invalid_assessment_limit(self):

        with self.assertRaises(ValueError):

            get_recent_assessments(
                limit=0,
                database_path=self.database_path
            )


if __name__ == "__main__":
    unittest.main()
