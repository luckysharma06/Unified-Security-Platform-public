
from pathlib import Path

from usp.database.connection import DATABASE_PATH

from usp.database.operations import get_target

from usp.database.assessment_operations import (
    create_assessment,
    update_assessment_status
)

from usp.database.finding_operations import create_finding

from usp.modules.website_security.zap_parser import parse_zap_report


def run_zap_assessment(
    report_path: str | Path,
    target_id: int,
    database_path: str | Path = DATABASE_PATH
) -> dict:
    """
    Import an OWASP ZAP JSON report into USP.

    Workflow:
    1. Verify the registered website target.
    2. Check authorization.
    3. Create an assessment.
    4. Parse the ZAP JSON report.
    5. Save findings into SQLite.
    6. Complete the assessment.
    """

    # ==========================================
    # 1. VERIFY TARGET
    # ==========================================

    target = get_target(
        target_id,
        database_path
    )

    if target is None:
        raise ValueError(
            f"Target ID {target_id} does not exist."
        )

    if target["target_type"] != "website":
        raise ValueError(
            "Selected target is not a registered website."
        )

    if target["authorization_status"] != "authorized":
        raise PermissionError(
            "ZAP assessment requires an authorized target."
        )

    # ==========================================
    # 2. CREATE ASSESSMENT
    # ==========================================

    assessment_id = create_assessment(
        target_id=target_id,
        assessment_type="website_security",
        tool_name="OWASP ZAP",
        input_name=Path(report_path).name,
        database_path=database_path
    )

    try:

        update_assessment_status(
            assessment_id,
            "running",
            database_path=database_path
        )

        # ======================================
        # 3. PARSE ZAP REPORT
        # ======================================

        findings = parse_zap_report(report_path)

        # ======================================
        # 4. SAVE FINDINGS
        # ======================================

        saved_finding_ids = []

        for finding in findings:

            finding_id = create_finding(
                assessment_id=assessment_id,
                source=finding["source"],
                title=finding["title"],
                severity=finding["severity"],
                affected_asset=finding["affected_asset"],
                external_id=finding["external_id"],
                description=finding["description"],
                evidence=finding["evidence"],
                recommendation=finding["recommendation"],
                database_path=database_path
            )

            saved_finding_ids.append(finding_id)

        # ======================================
        # 5. CREATE SUMMARY
        # ======================================

        summary = (
            f"OWASP ZAP report processed successfully. "
            f"Findings detected: {len(findings)}. "
            f"Findings saved: {len(saved_finding_ids)}."
        )

        update_assessment_status(
            assessment_id,
            "completed",
            summary=summary,
            database_path=database_path
        )

        # ======================================
        # 6. RETURN RESULTS
        # ======================================

        return {
            "assessment_id": assessment_id,
            "findings_detected": len(findings),
            "findings_saved": len(saved_finding_ids),
            "finding_ids": saved_finding_ids,
            "findings": findings,
            "summary": summary
        }

    except Exception as error:

        update_assessment_status(
            assessment_id,
            "failed",
            error_message=str(error),
            database_path=database_path
        )

        raise
