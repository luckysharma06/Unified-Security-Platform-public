
import tempfile
import unittest

from pathlib import Path

from usp.database.schema import initialize_database

from usp.database.operations import (
    create_target,
    get_target
)

from usp.database.assessment_operations import (
    create_assessment,
    get_assessment,
    update_assessment_status
)

from usp.database.finding_operations import (
    create_finding,
    get_finding,
    get_findings_for_assessment,
    update_finding_status
)

from usp.database.dashboard_operations import (
    get_dashboard_summary,
    get_findings_by_severity,
    get_recent_assessments
)


class TestCompleteDatabaseWorkflow(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.database_path = (
            Path(self.temp_dir.name) / "workflow_test.db"
        )

        initialize_database(self.database_path)

    def tearDown(self):

        self.temp_dir.cleanup()

    def test_complete_security_workflow(self):

        # =====================================
        # 1. REGISTER A TARGET
        # =====================================

        target_id = create_target(
            name="USP Integration Test",
            target_type="log_source",
            identifier="integration.log",
            authorization_status="authorized",
            database_path=self.database_path
        )

        target = get_target(
            target_id,
            self.database_path
        )

        self.assertEqual(
            target["name"],
            "USP Integration Test"
        )

        # =====================================
        # 2. CREATE AN ASSESSMENT
        # =====================================

        assessment_id = create_assessment(
            target_id=target_id,
            assessment_type="log_analysis",
            tool_name="USP Internal Analyzer",
            input_name="integration.log",
            database_path=self.database_path
        )

        update_assessment_status(
            assessment_id,
            "running",
            database_path=self.database_path
        )

        update_assessment_status(
            assessment_id,
            "completed",
            summary="Integration test completed.",
            database_path=self.database_path
        )

        assessment = get_assessment(
            assessment_id,
            self.database_path
        )

        self.assertEqual(
            assessment["status"],
            "completed"
        )

        # =====================================
        # 3. CREATE SECURITY FINDINGS
        # =====================================

        high_finding_id = create_finding(
            assessment_id=assessment_id,
            source="USP Integration Analyzer",
            title="Multiple Failed Login Attempts",
            severity="High",
            description="Several failed login attempts detected.",
            database_path=self.database_path
        )

        critical_finding_id = create_finding(
            assessment_id=assessment_id,
            source="USP Integration Analyzer",
            title="Critical Test Finding",
            severity="Critical",
            description="Critical test finding for integration.",
            database_path=self.database_path
        )

        # =====================================
        # 4. UPDATE FINDING STATUS
        # =====================================

        update_finding_status(
            critical_finding_id,
            "In Progress",
            self.database_path
        )

        high_finding = get_finding(
            high_finding_id,
            self.database_path
        )

        critical_finding = get_finding(
            critical_finding_id,
            self.database_path
        )

        self.assertEqual(
            high_finding["severity"],
            "High"
        )

        self.assertEqual(
            critical_finding["status"],
            "In Progress"
        )

        # =====================================
        # 5. VERIFY RELATIONSHIPS
        # =====================================

        findings = get_findings_for_assessment(
            assessment_id,
            self.database_path
        )

        self.assertEqual(len(findings), 2)

        for finding in findings:

            self.assertEqual(
                finding["assessment_id"],
                assessment_id
            )

        # =====================================
        # 6. VERIFY DASHBOARD STATISTICS
        # =====================================

        summary = get_dashboard_summary(
            self.database_path
        )

        self.assertEqual(summary["total_targets"], 1)
        self.assertEqual(summary["total_assessments"], 1)
        self.assertEqual(summary["open_findings"], 1)
        self.assertEqual(summary["critical_findings"], 1)

        severity_counts = get_findings_by_severity(
            self.database_path
        )

        self.assertEqual(severity_counts["High"], 1)
        self.assertEqual(severity_counts["Critical"], 1)

        # =====================================
        # 7. VERIFY RECENT ACTIVITY
        # =====================================

        recent = get_recent_assessments(
            limit=5,
            database_path=self.database_path
        )

        self.assertEqual(len(recent), 1)

        self.assertEqual(
            recent[0]["target_name"],
            "USP Integration Test"
        )


if __name__ == "__main__":
    unittest.main()
