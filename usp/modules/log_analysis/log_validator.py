
import ipaddress

from datetime import datetime, timezone


# Required CSV fields
REQUIRED_FIELDS = {
    "timestamp",
    "event_type",
    "username",
    "source_ip",
    "result"
}


# Supported event types
VALID_EVENT_TYPES = {
    "login"
}


# Supported authentication results
VALID_RESULTS = {
    "success",
    "failed"
}


def validate_and_normalize_records(
    records: list[dict[str, str | None]]
) -> tuple[list[dict[str, str]], list[dict[str, str | int]]]:
    """
    Validate and normalize parsed security log records.

    Returns:
        valid_records: Records that passed all checks.
        validation_errors: Records that failed validation.
    """

    valid_records = []
    validation_errors = []

    # Process each record individually
    for row_number, original_record in enumerate(records, start=2):

        errors = []

        # -------------------------------------
        # 1. NORMALIZE COLUMN HEADERS
        # -------------------------------------

        record = {}

        for key, value in original_record.items():

            if key is None:
                continue

            normalized_key = key.strip().lower()

            record[normalized_key] = value

        # -------------------------------------
        # 2. CHECK REQUIRED COLUMNS
        # -------------------------------------

        missing_columns = REQUIRED_FIELDS - record.keys()

        if missing_columns:

            validation_errors.append({
                "row": row_number,
                "message": (
                    "Missing required columns: "
                    + ", ".join(sorted(missing_columns))
                )
            })

            continue

        # -------------------------------------
        # 3. NORMALIZE FIELD VALUES
        # -------------------------------------

        timestamp = (
            str(record["timestamp"]).strip()
            if record["timestamp"] is not None
            else ""
        )

        event_type = (
            str(record["event_type"]).strip().lower()
            if record["event_type"] is not None
            else ""
        )

        username = (
            str(record["username"]).strip()
            if record["username"] is not None
            else ""
        )

        source_ip = (
            str(record["source_ip"]).strip()
            if record["source_ip"] is not None
            else ""
        )

        result = (
            str(record["result"]).strip().lower()
            if record["result"] is not None
            else ""
        )

        # -------------------------------------
        # 4. CHECK REQUIRED VALUES
        # -------------------------------------

        required_values = {
            "timestamp": timestamp,
            "event_type": event_type,
            "username": username,
            "source_ip": source_ip,
            "result": result
        }

        for field, value in required_values.items():

            if not value:

                errors.append(
                    f"{field} cannot be empty"
                )

        # -------------------------------------
        # 5. VALIDATE TIMESTAMP
        # -------------------------------------

        normalized_timestamp = None

        if timestamp:

            try:

                parsed_timestamp = datetime.fromisoformat(
                    timestamp.replace("Z", "+00:00")
                )

                if parsed_timestamp.utcoffset() is None:

                    errors.append(
                        "Timestamp must include a timezone"
                    )

                else:

                    normalized_timestamp = (
                        parsed_timestamp
                        .astimezone(timezone.utc)
                        .isoformat()
                        .replace("+00:00", "Z")
                    )

            except ValueError:

                errors.append(
                    "Invalid timestamp format"
                )

        # -------------------------------------
        # 6. VALIDATE IP ADDRESS
        # -------------------------------------

        normalized_ip = None

        if source_ip:

            try:

                normalized_ip = str(
                    ipaddress.ip_address(source_ip)
                )

            except ValueError:

                errors.append(
                    "Invalid source IP address"
                )

        # -------------------------------------
        # 7. VALIDATE EVENT TYPE
        # -------------------------------------

        if event_type and event_type not in VALID_EVENT_TYPES:

            errors.append(
                f"Unsupported event type: {event_type}"
            )

        # -------------------------------------
        # 8. VALIDATE AUTHENTICATION RESULT
        # -------------------------------------

        if result and result not in VALID_RESULTS:

            errors.append(
                f"Unsupported authentication result: {result}"
            )

        # -------------------------------------
        # 9. ACCEPT OR REJECT THE RECORD
        # -------------------------------------

        if errors:

            validation_errors.append({
                "row": row_number,
                "message": "; ".join(errors)
            })

        else:

            normalized_record = {
                "timestamp": normalized_timestamp,
                "event_type": event_type,
                "username": username,
                "source_ip": normalized_ip,
                "result": result
            }

            valid_records.append(normalized_record)

    return valid_records, validation_errors
