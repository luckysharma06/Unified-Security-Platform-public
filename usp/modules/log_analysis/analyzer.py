
from pathlib import Path

from usp.modules.log_analysis.csv_parser import (
    parse_csv_log
)

from usp.modules.log_analysis.log_validator import (
    validate_and_normalize_records
)

from usp.modules.log_analysis.detection_engine import (
    detect_repeated_failed_logins
)


def analyze_csv_log(
    file_path: str | Path,
    threshold: int = 5,
    window_minutes: int = 5
) -> dict:
    """
    Run the complete CSV security log analysis pipeline.

    Processing stages:
    1. Parse the CSV file.
    2. Validate and normalize the records.
    3. Detect suspicious authentication patterns.
    4. Return an analysis summary.

    This function does not save findings to SQLite.
    """

    # ==========================================
    # 1. PARSE CSV FILE
    # ==========================================

    records = parse_csv_log(file_path)

    # ==========================================
    # 2. VALIDATE AND NORMALIZE RECORDS
    # ==========================================

    valid_records, validation_errors = (
        validate_and_normalize_records(records)
    )

    # ==========================================
    # 3. DETECT SUSPICIOUS ACTIVITIES
    # ==========================================

    findings = detect_repeated_failed_logins(
        valid_records,
        threshold=threshold,
        window_minutes=window_minutes
    )

    # ==========================================
    # 4. RETURN ANALYSIS RESULTS
    # ==========================================

    return {
        "total_records": len(records),

        "valid_records": len(valid_records),

        "invalid_records": len(validation_errors),

        "validation_errors": validation_errors,

        "findings": findings
    }
