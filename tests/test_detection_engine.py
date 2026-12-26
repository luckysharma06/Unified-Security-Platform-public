
import unittest

from datetime import datetime, timedelta, timezone

from usp.modules.log_analysis.detection_engine import (
    detect_repeated_failed_logins
)


class TestDetectionEngine(unittest.TestCase):

    def create_event(
        self,
        offset_seconds=0,
        username="admin",
        source_ip="192.0.2.15",
        result="failed"
    ):

        base_time = datetime(
            2026, 11, 30, 10, 0, 0,
            tzinfo=timezone.utc
        )

        timestamp = (
            base_time + timedelta(seconds=offset_seconds)
        ).isoformat().replace("+00:00", "Z")

        return {
            "timestamp": timestamp,
            "event_type": "login",
            "username": username,
            "source_ip": source_ip,
            "result": result
        }

    def test_detects_five_failed_logins(self):

        records = [
            self.create_event(offset_seconds=i * 10)
            for i in range(5)
        ]

        findings = detect_repeated_failed_logins(records)

        self.assertEqual(len(findings), 1)

        self.assertEqual(
            findings[0]["attempt_count"],
            5
        )

        self.assertEqual(
            findings[0]["severity"],
            "Medium"
        )

        self.assertEqual(
            findings[0]["external_id"],
            "AUTH-001"
        )

    def test_four_failed_attempts_do_not_trigger_alert(self):

        records = [
            self.create_event(offset_seconds=i * 10)
            for i in range(4)
        ]

        findings = detect_repeated_failed_logins(records)

        self.assertEqual(len(findings), 0)

    def test_successful_logins_are_ignored(self):

        records = [
            self.create_event(
                offset_seconds=i * 10,
                result="success"
            )
            for i in range(5)
        ]

        findings = detect_repeated_failed_logins(records)

        self.assertEqual(len(findings), 0)

    def test_different_accounts_are_separated(self):

        records = [
            self.create_event(
                offset_seconds=i * 10,
                username="admin"
            )
            for i in range(3)
        ]

        records.extend([
            self.create_event(
                offset_seconds=i * 10,
                username="alice"
            )
            for i in range(2)
        ])

        findings = detect_repeated_failed_logins(records)

        self.assertEqual(len(findings), 0)

    def test_different_ips_are_separated(self):

        records = [
            self.create_event(
                offset_seconds=i * 10,
                source_ip="192.0.2.15"
            )
            for i in range(3)
        ]

        records.extend([
            self.create_event(
                offset_seconds=i * 10,
                source_ip="198.51.100.20"
            )
            for i in range(2)
        ])

        findings = detect_repeated_failed_logins(records)

        self.assertEqual(len(findings), 0)

    def test_attempts_outside_time_window_ignored(self):

        records = [
            self.create_event(offset_seconds=i * 360)
            for i in range(5)
        ]

        findings = detect_repeated_failed_logins(records)

        self.assertEqual(len(findings), 0)

    def test_custom_threshold(self):

        records = [
            self.create_event(offset_seconds=i * 10)
            for i in range(3)
        ]

        findings = detect_repeated_failed_logins(
            records,
            threshold=3,
            window_minutes=5
        )

        self.assertEqual(len(findings), 1)

        self.assertEqual(
            findings[0]["attempt_count"],
            3
        )

    def test_invalid_threshold_rejected(self):

        with self.assertRaises(ValueError):

            detect_repeated_failed_logins(
                [],
                threshold=0
            )

    def test_invalid_time_window_rejected(self):

        with self.assertRaises(ValueError):

            detect_repeated_failed_logins(
                [],
                window_minutes=0
            )

    def test_incomplete_record_rejected(self):

        records = [{
            "event_type": "login",
            "result": "failed"
        }]

        with self.assertRaises(ValueError):

            detect_repeated_failed_logins(records)


if __name__ == "__main__":
    unittest.main()
