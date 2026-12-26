
import tempfile
import unittest

from pathlib import Path

from usp.modules.log_analysis.analyzer import analyze_csv_log


class TestLogAnalyzer(unittest.TestCase):

    def setUp(self):
        # Create a temporary folder for test files
        self.temp_dir = tempfile.TemporaryDirectory()

        self.log_file = (
            Path(self.temp_dir.name) / "test_logs.csv"
        )

    def tearDown(self):
        # Remove temporary files after each test
        self.temp_dir.cleanup()

    def test_complete_analysis_pipeline(self):

        self.log_file.write_text(
            "timestamp,event_type,username,source_ip,result\n"
            "2026-11-30T10:00:00Z,login,admin,192.0.2.15,failed\n"
            "2026-11-30T10:00:10Z,login,admin,192.0.2.15,failed\n"
            "2026-11-30T10:00:20Z,login,admin,192.0.2.15,failed\n"
            "2026-11-30T10:00:30Z,login,admin,192.0.2.15,failed\n"
            "2026-11-30T10:00:40Z,login,admin,192.0.2.15,failed\n",
            encoding="utf-8"
        )

        result = analyze_csv_log(self.log_file)

        self.assertEqual(result["total_records"], 5)
        self.assertEqual(result["valid_records"], 5)
        self.assertEqual(result["invalid_records"], 0)
        self.assertEqual(len(result["findings"]), 1)

        self.assertEqual(
            result["findings"][0]["external_id"],
            "AUTH-001"
        )

    def test_invalid_record_does_not_stop_analysis(self):

        self.log_file.write_text(
            "timestamp,event_type,username,source_ip,result\n"
            "2026-11-30T10:00:00Z,login,admin,192.0.2.15,failed\n"
            "2026-11-30T10:00:10Z,login,,192.0.2.15,failed\n",
            encoding="utf-8"
        )

        result = analyze_csv_log(self.log_file)

        self.assertEqual(result["total_records"], 2)
        self.assertEqual(result["valid_records"], 1)
        self.assertEqual(result["invalid_records"], 1)
        self.assertEqual(len(result["findings"]), 0)

    def test_custom_detection_threshold(self):

        self.log_file.write_text(
            "timestamp,event_type,username,source_ip,result\n"
            "2026-11-30T10:00:00Z,login,admin,192.0.2.15,failed\n"
            "2026-11-30T10:00:10Z,login,admin,192.0.2.15,failed\n"
            "2026-11-30T10:00:20Z,login,admin,192.0.2.15,failed\n",
            encoding="utf-8"
        )

        result = analyze_csv_log(
            self.log_file,
            threshold=3,
            window_minutes=5
        )

        self.assertEqual(len(result["findings"]), 1)

    def test_missing_file_rejected(self):

        missing_file = (
            Path(self.temp_dir.name) / "missing.csv"
        )

        with self.assertRaises(FileNotFoundError):
            analyze_csv_log(missing_file)

    def test_no_suspicious_activity(self):

        self.log_file.write_text(
            "timestamp,event_type,username,source_ip,result\n"
            "2026-11-30T10:00:00Z,login,admin,192.0.2.15,failed\n"
            "2026-11-30T10:00:10Z,login,admin,192.0.2.15,success\n",
            encoding="utf-8"
        )

        result = analyze_csv_log(self.log_file)

        self.assertEqual(len(result["findings"]), 0)


if __name__ == "__main__":
    unittest.main()
