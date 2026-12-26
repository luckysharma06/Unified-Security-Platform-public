
import tempfile
import unittest

from pathlib import Path

from usp.database.schema import initialize_database

from usp.database.operations import (
    create_target,
    get_all_targets
)

from usp.database.assessment_operations import (
    get_all_assessments
)

from usp.database.finding_operations import (
    get_all_findings
)

from usp.modules.log_analysis.analysis_service import (
    run_log_analysis
)


class TestLogAnalysisService(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.temp_path = Path(self.temp_dir.name)

        self.database_path = self.temp_path / "test_usp.db"

        self.log_file = self.temp_path / "test_logs.csv"

        initialize_database(self.database_path)

        # Create an authorized log source
        self.target_id = create_target(
            name="Log Analysis Test Target",
            target_type="log_source",
            identifier="test_logs",
            authorization_status="authorized",
            database_path=self.database_path
        )

        # Prepare five failed login attempts
        self.log_file.write_text(
            "timestamp,event_type,username,source_ip,result\n"
            "2026-11-30T10:00:00Z,login,admin,192.0.2.15,failed\n"
            "2026-11-30T10:00:10Z,login,admin,192.0.2.15,failed\n"
            "2026-11-30T10:00:20Z,login,admin,192.0.2.15,failed\n"
            "2026-11-30T10:00:30Z,login,admin,192.0.2.15,failed\n"
            "2026-11-30T10:00:40Z,login,admin,192.0.2.15,failed\n",
            encoding="utf-8"
        )

    def tearDown(self):

        self.temp_dir.cleanup()

    def test_analysis_and_finding_storage(self):

        result = run_log_analysis(
            self.log_file,
            self.target_id,
            database_path=self.database_path
        )

        self.assertEqual(result["total_records"], 5)

        self.assertEqual(result["findings_detected"], 1)

        self.assertEqual(result["findings_saved"], 1)

        assessments = get_all_assessments(
            self.database_path
        )

        findings = get_all_findings(
            self.database_path
        )

        self.assertEqual(len(assessments), 1)

        self.assertEqual(assessments[0]["status"], "completed")

        self.assertEqual(len(findings), 1)

        self.assertEqual(findings[0]["severity"], "Medium")

        self.assertEqual(
            findings[0]["external_id"],
            "AUTH-001"
        )

    def test_unauthorized_target_rejected(self):

        pending_target_id = create_target(
            name="Pending Test Target",
            target_type="log_source",
            identifier="pending_logs",
            authorization_status="pending",
            database_path=self.database_path
        )

        with self.assertRaises(PermissionError):

            run_log_analysis(
                self.log_file,
                pending_target_id,
                database_path=self.database_path
            )

        assessments = get_all_assessments(
            self.database_path
        )

        self.assertEqual(len(assessments), 0)

    def test_failed_analysis_is_recorded(self):

        missing_file = (
            self.temp_path / "missing_logs.csv"
        )

        with self.assertRaises(FileNotFoundError):

            run_log_analysis(
                missing_file,
                self.target_id,
                database_path=self.database_path
            )

        assessments = get_all_assessments(
            self.database_path
        )

        self.assertEqual(len(assessments), 1)

        self.assertEqual(
            assessments[0]["status"],
            "failed"
        )

        self.assertIsNotNone(
            assessments[0]["error_message"]
        )


if __name__ == "__main__":
    unittest.main()
