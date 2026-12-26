
import json

from html.parser import HTMLParser
from pathlib import Path


class HTMLTextExtractor(HTMLParser):
    """Extract readable text from HTML content."""

    def __init__(self):
        super().__init__()
        self.text_parts = []

    def handle_data(self, data):
        cleaned_text = data.strip()

        if cleaned_text:
            self.text_parts.append(cleaned_text)


def clean_html(value: str | None) -> str | None:
    """Convert HTML content into readable plain text."""

    if not value:
        return None

    parser = HTMLTextExtractor()
    parser.feed(value)

    return " ".join(parser.text_parts)


def map_zap_severity(riskcode: int) -> str:
    """Convert ZAP risk codes into USP severity levels."""

    severity_mapping = {
        3: "High",
        2: "Medium",
        1: "Low",
        0: "Informational"
    }

    if riskcode not in severity_mapping:
        raise ValueError(f"Unsupported ZAP risk code: {riskcode}")

    return severity_mapping[riskcode]



def parse_zap_report(report_path: str | Path) -> list[dict]:
    """
    Read a ZAP JSON report and convert its alerts
    into USP-compatible finding dictionaries.
    """

    report_path = Path(report_path)

    if not report_path.exists():
        raise FileNotFoundError(
            f"ZAP report not found: {report_path}"
        )

    with report_path.open("r", encoding="utf-8") as report_file:
        report_data = json.load(report_file)

    if not isinstance(report_data, dict):
        raise ValueError("Invalid ZAP report: expected a JSON object.")

    if "site" not in report_data:
        raise ValueError("Invalid ZAP report: missing 'site' field.")

    sites = report_data["site"]

    if not isinstance(sites, list):
        raise ValueError("Invalid ZAP report: 'site' must be a list.")


    findings = []

    for site in sites:

        if not isinstance(site, dict):
            raise ValueError(
                "Invalid ZAP report: each site must be an object."
            )

        if "alerts" not in site:
            raise ValueError(
                "Invalid ZAP report: site is missing 'alerts'."
            )

        alerts = site["alerts"]

        if not isinstance(alerts, list):
            raise ValueError(
                "Invalid ZAP report: 'alerts' must be a list."
            )

        site_url = site.get("@name", "")

        for alert in alerts:

            if not isinstance(alert, dict):
                raise ValueError(
                    "Invalid ZAP report: each alert must be an object."
                )

            riskcode = int(alert.get("riskcode", -1))

            finding = {
                "source": "OWASP ZAP",
                "external_id": str(alert.get("pluginid", "")),
                "title": alert.get("alert", "Unknown Alert"),
                "severity": map_zap_severity(riskcode),
                "affected_asset": site_url,
                "description": clean_html(alert.get("desc")),
                "recommendation": clean_html(alert.get("solution")),
                "evidence": json.dumps(
                    alert.get("instances", []),
                    ensure_ascii=False
                ),
                "status": "Open"
            }

            findings.append(finding)

    return findings
