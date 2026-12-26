
import unittest

from usp.modules.log_analysis.log_validator import (
    validate_and_normalize_records
)


class TestLogValidator(unittest.TestCase):

    def create_valid_record(self):

        return {
            "timestamp": "2026-11-30T10:15:20Z",
            "event_type": "login",
            "username": "admin",
            "source_ip": "192.0.2.15",
            "result": "failed"
        }

    def test_valid_record_accepted(self):

        records = [self.create_valid_record()]

        valid, errors = validate_and_normalize_records(records)

        self.assertEqual(len(valid), 1)
        self.assertEqual(len(errors), 0)

    def test_whitespace_and_case_normalized(self):

        record = self.create_valid_record()

        record["username"] = " admin "
        record["event_type"] = " LOGIN "
        record["result"] = " FAILED "

        valid, errors = validate_and_normalize_records([record])

        self.assertEqual(len(errors), 0)
        self.assertEqual(valid[0]["username"], "admin")
        self.assertEqual(valid[0]["event_type"], "login")
        self.assertEqual(valid[0]["result"], "failed")

    def test_invalid_ip_rejected(self):

        record = self.create_valid_record()

        record["source_ip"] = "invalid-ip"

        valid, errors = validate_and_normalize_records([record])

        self.assertEqual(len(valid), 0)
        self.assertEqual(len(errors), 1)

        self.assertIn(
            "Invalid source IP address",
            errors[0]["message"]
        )

    def test_invalid_timestamp_rejected(self):

        record = self.create_valid_record()

        record["timestamp"] = "not-a-timestamp"

        valid, errors = validate_and_normalize_records([record])

        self.assertEqual(len(valid), 0)
        self.assertIn(
            "Invalid timestamp format",
            errors[0]["message"]
        )

    def test_missing_username_rejected(self):

        record = self.create_valid_record()

        record["username"] = ""

        valid, errors = validate_and_normalize_records([record])

        self.assertEqual(len(valid), 0)

        self.assertIn(
            "username cannot be empty",
            errors[0]["message"]
        )

    def test_unsupported_event_type_rejected(self):

        record = self.create_valid_record()

        record["event_type"] = "file_access"

        valid, errors = validate_and_normalize_records([record])

        self.assertEqual(len(valid), 0)

        self.assertIn(
            "Unsupported event type",
            errors[0]["message"]
        )

    def test_unsupported_result_rejected(self):

        record = self.create_valid_record()

        record["result"] = "unknown"

        valid, errors = validate_and_normalize_records([record])

        self.assertEqual(len(valid), 0)

        self.assertIn(
            "Unsupported authentication result",
            errors[0]["message"]
        )

    def test_missing_required_column_rejected(self):

        record = self.create_valid_record()

        del record["source_ip"]

        valid, errors = validate_and_normalize_records([record])

        self.assertEqual(len(valid), 0)

        self.assertIn(
            "Missing required columns",
            errors[0]["message"]
        )

    def test_timezone_normalized_to_utc(self):

        record = self.create_valid_record()

        record["timestamp"] = "2026-11-30T15:45:20+05:30"

        valid, errors = validate_and_normalize_records([record])

        self.assertEqual(len(errors), 0)

        self.assertEqual(
            valid[0]["timestamp"],
            "2026-11-30T10:15:20Z"
        )

    def test_invalid_record_does_not_stop_valid_records(self):

        valid_record = self.create_valid_record()

        invalid_record = self.create_valid_record()
        invalid_record["source_ip"] = "invalid-ip"

        valid, errors = validate_and_normalize_records(
            [valid_record, invalid_record]
        )

        self.assertEqual(len(valid), 1)
        self.assertEqual(len(errors), 1)


if __name__ == "__main__":
    unittest.main()
