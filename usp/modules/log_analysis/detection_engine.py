
from collections import defaultdict
from datetime import datetime, timedelta, timezone


# =====================================================
# 1. DETECTION RULE CONFIGURATION
# =====================================================

RULE_ID = "AUTH-001"

RULE_TITLE = "Repeated Failed Login Attempts"

RULE_SEVERITY = "Medium"

DEFAULT_THRESHOLD = 5

DEFAULT_WINDOW_MINUTES = 5


def detect_repeated_failed_logins(
    records: list[dict[str, str]],
    threshold: int = DEFAULT_THRESHOLD,
    window_minutes: int = DEFAULT_WINDOW_MINUTES
) -> list[dict[str, str | int]]:
    """
    Detect repeated failed login attempts from the same
    username and source IP within a specified time window.

    Returns structured security findings.
    """

    # =================================================
    # 2. VALIDATE DETECTION SETTINGS
    # =================================================

    if (
        isinstance(threshold, bool)
        or not isinstance(threshold, int)
        or threshold < 1
    ):

        raise ValueError(
            "Threshold must be a positive integer."
        )

    if (
        isinstance(window_minutes, bool)
        or not isinstance(window_minutes, int)
        or window_minutes < 1
    ):

        raise ValueError(
            "Window must be a positive integer."
        )

    time_window = timedelta(minutes=window_minutes)

    # =================================================
    # 3. GROUP FAILED LOGIN EVENTS
    # =================================================

    grouped_events = defaultdict(list)

    for record in records:

        # Only examine failed login events
        if record.get("event_type") != "login":
            continue

        if record.get("result") != "failed":
            continue

        username = record.get("username")

        source_ip = record.get("source_ip")

        timestamp = record.get("timestamp")

        if not username or not source_ip or not timestamp:

            raise ValueError(
                "Detection engine received an incomplete "
                "normalized login record."
            )

        # Convert the timestamp into a datetime object
        try:

            event_time = datetime.fromisoformat(
                timestamp.replace("Z", "+00:00")
            )

        except ValueError as error:

            raise ValueError(
                "Detection engine received an invalid timestamp."
            ) from error

        if event_time.utcoffset() is None:

            raise ValueError(
                "Detection engine requires timezone-aware timestamps."
            )

        # Standardize time to UTC
        event_time = event_time.astimezone(timezone.utc)

        # Group using username and source IP
        group_key = (username, source_ip)

        grouped_events[group_key].append(
            (event_time, record)
        )

    # =================================================
    # 4. ANALYSE EACH GROUP
    # =================================================

    detected_findings = []

    for (username, source_ip), events in grouped_events.items():

        # Sort login events by timestamp
        events.sort(key=lambda item: item[0])

        # Sliding-window starting position
        left = 0

        for right, current_event in enumerate(events):

            current_time = current_event[0]

            # Remove events outside the allowed time window
            while (
                left <= right
                and current_time - events[left][0] > time_window
            ):

                left += 1

            # Count events inside the current time window
            attempt_count = right - left + 1

            # Check whether the threshold has been reached
            if attempt_count >= threshold:

                first_event = events[left][1]

                last_event = events[right][1]

                first_timestamp = first_event["timestamp"]

                last_timestamp = last_event["timestamp"]

                # =================================================
                # 5. GENERATE A STRUCTURED SECURITY FINDING
                # =================================================

                finding = {

                    "external_id": RULE_ID,

                    "source": "USP Rule Engine",

                    "title": RULE_TITLE,

                    "severity": RULE_SEVERITY,

                    "affected_asset": f"Account: {username}",

                    "description": (
                        f"Detected {attempt_count} failed login "
                        f"attempts for account '{username}' "
                        f"from source IP {source_ip} "
                        f"within {window_minutes} minutes. "
                        "This activity may indicate a brute-force "
                        "attempt, but does not prove compromise."
                    ),

                    "evidence": (
                        f"Username: {username}; "
                        f"Source IP: {source_ip}; "
                        f"Failed attempts: {attempt_count}; "
                        f"First attempt: {first_timestamp}; "
                        f"Last attempt: {last_timestamp}"
                    ),

                    "recommendation": (
                        "Review the authentication logs, verify "
                        "whether the activity was legitimate, "
                        "and consider appropriate protections "
                        "such as multi-factor authentication "
                        "and login rate limiting."
                    ),

                    "detected_at": last_timestamp,

                    "attempt_count": attempt_count,

                    "username": username,

                    "source_ip": source_ip,

                    "window_start": first_timestamp,

                    "window_end": last_timestamp
                }

                detected_findings.append(finding)

                # Generate one alert per username/IP group
                # for the first qualifying time window.
                break

    return detected_findings
