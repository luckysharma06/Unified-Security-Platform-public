
from pathlib import Path

from usp.modules.log_analysis.analyzer import analyze_csv_log

from usp.database.operations import get_target

from usp.database.assessment_operations import (
    create_assessment,
    update_assessment_status
)

from usp.database.finding_operations import create_finding

from usp.database.connection import DATABASE_PATH


def run_log_analysis(
    file_path: str | Path,
    target_id: int,
    threshold: int = 5,
    window_minutes: int = 5,
    database_path: str | Path = DATABASE_PATH
) -> dict:
    """
    Run security log analysis and save detected findings
    into the USP SQLite database.

    Workflow:
    1. Verify the registered target.
    2. Check its authorization status.
    3. Create an assessment record.
    4. Run the analysis pipeline.
    5. Store detected findings.
    6. Update assessment status.
    7. Return the analysis summary.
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

    if target["target_type"] != "log_source":

        raise ValueError(
            "Selected target is not a registered log source."
        )

    if target["authorization_status"] != "authorized":

        raise PermissionError(
            "Log analysis requires an authorized target."
        )

    # ==========================================
    # 2. CREATE ASSESSMENT RECORD
    # ==========================================

    assessment_id = create_assessment(
        target_id=target_id,
        assessment_type="log_analysis",
        tool_name="USP Internal Log Analyzer",
        input_name=Path(file_path).name,
        database_path=database_path
    )

    try:

        # Mark assessment as running
        update_assessment_status(
            assessment_id,
            "running",
            database_path=database_path
        )

        # ======================================
        # 3. RUN THE ANALYSIS PIPELINE
        # ======================================

        analysis_result = analyze_csv_log(
            file_path,
            threshold=threshold,
            window_minutes=window_minutes
        )

        # ======================================
        # 4. SAVE DETECTED FINDINGS
        # ======================================

        saved_findings = []

        for finding in analysis_result["findings"]:

            finding_id = create_finding(
                assessment_id=assessment_id,
                source=finding["source"],
                external_id=finding["external_id"],
                affected_asset=finding["affected_asset"],
                title=finding["title"],
                severity=finding["severity"],
                description=finding["description"],
                evidence=finding["evidence"],
                recommendation=finding["recommendation"],
                detected_at=finding["detected_at"],
                database_path=database_path
            )

            saved_findings.append(finding_id)

        # ======================================
        # 5. UPDATE ASSESSMENT SUMMARY
        # ======================================

        summary = (
            f"Processed {analysis_result['total_records']} records. "
            f"Valid: {analysis_result['valid_records']}. "
            f"Invalid: {analysis_result['invalid_records']}. "
            f"Findings detected: {len(analysis_result['findings'])}. "
            f"Findings saved: {len(saved_findings)}."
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
            "total_records": analysis_result["total_records"],
            "valid_records": analysis_result["valid_records"],
            "invalid_records": analysis_result["invalid_records"],
            "findings_detected": len(analysis_result["findings"]),
            "findings_saved": len(saved_findings),
            "finding_ids": saved_findings,
            "validation_errors": analysis_result["validation_errors"],
            "findings": analysis_result["findings"]
        }

    except Exception as error:

        # Record failed assessment instead of leaving it running
        update_assessment_status(
            assessment_id,
            "failed",
            error_message=str(error),
            database_path=database_path
        )

        raise
