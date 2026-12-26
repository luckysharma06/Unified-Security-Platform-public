
import tempfile
import unittest

from pathlib import Path

from usp.modules.log_analysis.csv_parser import parse_csv_log


class TestCSVParser(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.test_file = (
            Path(self.temp_dir.name) / "test_logs.csv"
        )

    def tearDown(self):

        self.temp_dir.cleanup()

    def test_parse_valid_csv(self):

        self.test_file.write_text(
            "username,source_ip,result\n"
            "admin,192.0.2.15,failed\n"
            "alice,198.51.100.20,success\n",
            encoding="utf-8"
        )

        records = parse_csv_log(self.test_file)

        self.assertEqual(len(records), 2)

        self.assertEqual(
            records[0]["username"],
            "admin"
        )

        self.assertEqual(
            records[0]["result"],
            "failed"
        )

    def test_missing_file_rejected(self):

        with self.assertRaises(FileNotFoundError):

            parse_csv_log(
                Path(self.temp_dir.name) / "missing.csv"
            )

    def test_empty_file_rejected(self):

        self.test_file.write_text(
            "",
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):

            parse_csv_log(self.test_file)

    def test_extra_csv_values_rejected(self):

        self.test_file.write_text(
            "username,result\n"
            "admin,failed,unexpected\n",
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):

            parse_csv_log(self.test_file)

    def test_missing_value_preserved_for_validation(self):

        self.test_file.write_text(
            "username,result\n"
            "admin,\n",
            encoding="utf-8"
        )

        records = parse_csv_log(self.test_file)

        self.assertEqual(
            records[0]["result"],
            ""
        )

    def test_absent_csv_value_returns_none(self):

        self.test_file.write_text(
            "username,result\n"
            "admin\n",
            encoding="utf-8"
        )

        records = parse_csv_log(self.test_file)

        self.assertIsNone(
             records[0]["result"]
        )

    def test_utf8_bom_supported(self):

        self.test_file.write_text(
            "username,result\n"
            "admin,failed\n",
            encoding="utf-8-sig"
        )

        records = parse_csv_log(self.test_file)

        self.assertEqual(
            records[0]["username"],
            "admin"
        )


if __name__ == "__main__":
    unittest.main()
