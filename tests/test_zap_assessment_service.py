
import json
import tempfile
import unittest

from pathlib import Path

from usp.database.schema import initialize_database
from usp.database.operations import create_target
from usp.database.assessment_operations import get_assessment
from usp.database.finding_operations import get_findings_for_assessment

from usp.modules.website_security.assessment_service import (
    run_zap_assessment
)



class TestZAPAssessmentService(unittest.TestCase):

    def setUp(self):
        """Prepare an isolated database for each test."""

        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.database_path = (
            Path(self.temp_dir.name) / "test_usp.db"
        )

        initialize_database(self.database_path)

        self.target_id = create_target(
            name="Test Website",
            target_type="website",
            identifier="http://127.0.0.1:3000",
            authorization_status="authorized",
            database_path=self.database_path
        )

    def create_sample_report(self):
        """Create a small ZAP JSON report for testing."""

        report_path = (
            Path(self.temp_dir.name) / "zap-report.json"
        )

        report_data = {
            "site": [
                {
                    "@name": "http://127.0.0.1:3000",
                    "alerts": [
                        {
                            "pluginid": "10038",
                            "alert": "Content Security Policy Header Not Set",
                            "riskcode": "2",
                            "desc": "<p>Content Security Policy is missing.</p>",
                            "solution": "<p>Configure a Content Security Policy.</p>",
                            "instances": [
                                {
                                    "uri": "http://127.0.0.1:3000/",
                                    "method": "GET"
                                }
                            ]
                        },
                        {
                            "pluginid": "10110",
                            "alert": "Dangerous JS Functions",
                            "riskcode": "1",
                            "desc": "<p>Potentially dangerous JavaScript functions detected.</p>",
                            "solution": "<p>Review JavaScript usage.</p>",
                            "instances": []
                        }
                    ]
                }
            ]
        }

        report_path.write_text(
            json.dumps(report_data),
            encoding="utf-8"
        )

        return report_path


    def test_successful_zap_assessment(self):
        """Verify that ZAP findings are saved into SQLite."""

        report_path = self.create_sample_report()

        result = run_zap_assessment(
            report_path=report_path,
            target_id=self.target_id,
            database_path=self.database_path
        )

        # Verify service result
        self.assertEqual(result["findings_detected"], 2)
        self.assertEqual(result["findings_saved"], 2)

        # Verify assessment in SQLite
        assessment = get_assessment(
            result["assessment_id"],
            self.database_path
        )

        self.assertEqual(assessment["tool_name"], "OWASP ZAP")
        self.assertIsNotNone(assessment["completed_at"])
        self.assertIsNotNone(assessment)
        self.assertEqual(assessment["status"], "completed")
        self.assertEqual(
            assessment["assessment_type"],
            "website_security"
        )

        # Verify findings in SQLite
        findings = get_findings_for_assessment(
            result["assessment_id"],
            self.database_path
        )

        self.assertEqual(len(findings), 2)

        severities = {
            finding["severity"]
            for finding in findings
        }

        self.assertEqual(severities, {"Medium", "Low"})


    def test_unauthorized_target_rejected(self):
        """Verify that unauthorized targets cannot be assessed."""

        unauthorized_target_id = create_target(
            name="Unauthorized Website",
            target_type="website",
            identifier="http://example.com",
            authorization_status="pending",
            database_path=self.database_path
        )

        report_path = self.create_sample_report()

        with self.assertRaises(PermissionError):
            run_zap_assessment(
                report_path=report_path,
                target_id=unauthorized_target_id,
                database_path=self.database_path
            )

    def test_wrong_target_type_rejected(self):
        """Verify that non-website targets cannot be assessed."""

        log_target_id = create_target(
            name="Test Log Source",
            target_type="log_source",
            identifier="server.log",
            authorization_status="authorized",
            database_path=self.database_path
        )

        report_path = self.create_sample_report()

        with self.assertRaises(ValueError):
            run_zap_assessment(
                report_path=report_path,
                target_id=log_target_id,
                database_path=self.database_path
            )


    def test_nonexistent_target_rejected(self):
        """Verify that nonexistent targets cannot be assessed."""

        report_path = self.create_sample_report()

        nonexistent_target_id = 999999

        with self.assertRaises(ValueError):
            run_zap_assessment(
                report_path=report_path,
                target_id=nonexistent_target_id,
                database_path=self.database_path
            )



    def test_invalid_json_report_marks_assessment_failed(self):
        """Verify invalid JSON marks the assessment as failed."""

        report_path = (
            Path(self.temp_dir.name) / "invalid-zap-report.json"
        )

        report_path.write_text(
            '{"site": [invalid json}',
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            run_zap_assessment(
                report_path=report_path,
                target_id=self.target_id,
                database_path=self.database_path
            )

        # Retrieve the assessment created before parsing failed
        from usp.database.assessment_operations import (
            get_assessments_for_target
        )

        assessments = get_assessments_for_target(
            self.target_id,
            self.database_path
        )

        self.assertEqual(len(assessments), 1)

        assessment = assessments[0]

        self.assertEqual(assessment["status"], "failed")
        self.assertIsNotNone(assessment["error_message"])
        self.assertIsNotNone(assessment["completed_at"])
