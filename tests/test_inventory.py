import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.asset_inventory import build_inventory
from src.data_loader import read_csv
from src.main import ROOT
from src.validator import validate

SOURCE = ROOT / "source/practice-data.csv"
EXPECTED = {
    "LAB-01": (8, 3, 3, 2, 1, 2, 5, "Consultation|Installation"),
    "LAB-02": (10, 4, 0, 6, 5, 1, 4, "Consultation|Installation|Repair"),
    "LAB-03": (6, 3, 1, 2, 1, 2, 3, "Installation|Repair"),
}
COUNT_FIELDS = (
    "total_events", "high_severity_events", "medium_severity_events", "low_severity_events",
    "allowed_events", "denied_events", "review_events",
)
EXPECTED_SUMMARY = {
    "total_records": 24, "unique_assets": 3, "unique_event_identifiers": 24,
    "unique_services": 3, "missing_input_values": 0, "verified_owners": 0, "unverified_owners": 3,
    "severity_distribution": {"high": 10, "medium": 4, "low": 10},
    "decision_distribution": {"allow": 7, "deny": 5, "review": 12},
    "event_type_distribution": {"configuration_change": 11, "access_denied": 8, "login": 5},
    "service_distribution": {"Installation": 9, "Consultation": 8, "Repair": 7},
}


def verify_outputs(test, source, output, working):
    with (output / "asset-register.csv").open(encoding="utf-8", newline="") as stream:
        register = list(csv.DictReader(stream))
    with source.open(encoding="utf-8-sig", newline="") as stream:
        events = list(csv.DictReader(stream))
    test.assertEqual([row["asset_id"] for row in register], list(EXPECTED))
    for row in register:
        asset = row["asset_id"]
        actual = (*[int(row[field]) for field in COUNT_FIELDS], row["services"])
        test.assertEqual(actual, EXPECTED[asset])
        test.assertEqual(row["source_event_ids"].split("|"),
                         [event["event_id"] for event in events if event["asset"] == asset])
        test.assertEqual(row["data_source"], source.name)
        test.assertEqual((row["owner"], row["ownership_status"]),
                         ("Not provided in source", "Unverified"))
    test.assertEqual(json.loads((output / "audit-summary.json").read_text(encoding="utf-8")),
                     EXPECTED_SUMMARY)
    test.assertEqual(source.read_bytes(), working.read_bytes())


class InventoryTests(unittest.TestCase):
    def test_order_independent_of_input(self):
        rows = validate(*read_csv(SOURCE.read_bytes()))
        register, _ = build_inventory(reversed(rows), SOURCE.name)
        self.assertEqual([row["asset_id"] for row in register], list(EXPECTED))

    def test_end_to_end_register_summary_and_integrity(self):
        before = SOURCE.read_bytes()
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)
            result = subprocess.run(
                [sys.executable, "-m", "src.main", "--output-dir", folder],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            verify_outputs(self, SOURCE, output, output / "working-data.csv")
            self.assertEqual(before, SOURCE.read_bytes())
            self.assertIn("SHA-256 matched", result.stdout)
