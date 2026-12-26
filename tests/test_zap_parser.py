
import json
import tempfile
import unittest

from pathlib import Path

from usp.modules.website_security.zap_parser import (
    clean_html,
    map_zap_severity,
    parse_zap_report
)


class TestZAPParser(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.test_file = (
            Path(self.temp_dir.name) / "test_zap_report.json"
        )

    def tearDown(self):

        self.temp_dir.cleanup()

    def test_clean_html(self):

        result = clean_html("<p>Hello <b>USP</b></p>")

        self.assertEqual(result, "Hello USP")

    def test_clean_empty_html(self):

        result = clean_html("")

        self.assertIsNone(result)

    def test_severity_mapping(self):

        expected = {
            3: "High",
            2: "Medium",
            1: "Low",
            0: "Informational"
        }

        for riskcode, severity in expected.items():

            with self.subTest(riskcode=riskcode):

                self.assertEqual(
                    map_zap_severity(riskcode),
                    severity
                )

    def test_invalid_severity_rejected(self):

        with self.assertRaises(ValueError):

            map_zap_severity(5)

    def test_parse_valid_report(self):

        report_data = {
            "site": [
                {
                    "@name": "http://localhost:3000",
                    "alerts": [
                        {
                            "pluginid": "10038",
                            "alert": "CSP Header Not Set",
                            "riskcode": "2",
                            "desc": "<p>Missing CSP header</p>",
                            "solution": "<p>Add CSP header</p>",
                            "instances": [
                                {
                                    "uri": "http://localhost:3000",
                                    "method": "GET"
                                }
                            ]
                        }
                    ]
                }
            ]
        }

        self.test_file.write_text(
            json.dumps(report_data),
            encoding="utf-8"
        )

        findings = parse_zap_report(self.test_file)

        self.assertEqual(len(findings), 1)

        self.assertEqual(
            findings[0]["source"],
            "OWASP ZAP"
        )

        self.assertEqual(
            findings[0]["severity"],
            "Medium"
        )

        self.assertEqual(
            findings[0]["title"],
            "CSP Header Not Set"
        )

        self.assertEqual(
            findings[0]["affected_asset"],
            "http://localhost:3000"
        )

        self.assertEqual(
            findings[0]["description"],
            "Missing CSP header"
        )

        self.assertEqual(
            findings[0]["status"],
            "Open"
        )

    def test_empty_report_returns_no_findings(self):

        report_data = {
            "site": []
        }

        self.test_file.write_text(
            json.dumps(report_data),
            encoding="utf-8"
        )

        findings = parse_zap_report(self.test_file)

        self.assertEqual(findings, [])

    def test_missing_site_field_rejected(self):

        report_data = {}

        self.test_file.write_text(
            json.dumps(report_data),
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):

            parse_zap_report(self.test_file)

    def test_missing_report_rejected(self):

        missing_file = (
            Path(self.temp_dir.name) / "missing.json"
        )

        with self.assertRaises(FileNotFoundError):

            parse_zap_report(missing_file)

    def test_invalid_json_rejected(self):

        self.test_file.write_text(
            "{invalid json}",
            encoding="utf-8"
        )

        with self.assertRaises(json.JSONDecodeError):

            parse_zap_report(self.test_file)

    def test_invalid_site_structure_rejected(self):

            report_data = {
                "site": ["invalid site data"]
            }

            self.test_file.write_text(
                json.dumps(report_data),
                encoding="utf-8"
            )

            with self.assertRaises(ValueError):

                parse_zap_report(self.test_file)

    def test_invalid_alerts_structure_rejected(self):

            report_data = {
                "site": [
                    {
                        "@name": "http://localhost:3000",
                        "alerts": "invalid alerts data"
                    }
                ]
            }

            self.test_file.write_text(
                json.dumps(report_data),
                encoding="utf-8"
            )

            with self.assertRaises(ValueError):

                parse_zap_report(self.test_file)


if __name__ == "__main__":
    unittest.main()
