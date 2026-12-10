import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.data_loader import InputError, read_csv
from src.validator import FIELDS, validate

HEADER = ",".join(FIELDS)
EVENT = "0001,LAB-A,Repair,low,access_denied,allow"


class ValidationTests(unittest.TestCase):
    def rejected(self, data, message):
        with self.assertRaisesRegex(InputError, message):
            validate(*read_csv(data.encode()))

    def test_empty(self):
        self.rejected("", "Empty input")

    def test_header_only(self):
        self.rejected(HEADER, "Header-only")

    def test_missing_column(self):
        self.rejected(HEADER.replace(",decision", ""), "missing=.*decision")

    def test_unexpected_column(self):
        self.rejected(HEADER + ",extra", "unexpected=.*extra")

    def test_duplicate_column(self):
        self.rejected(HEADER + ",asset", "duplicate columns=True")

    def test_blank_fields(self):
        for index, field in enumerate(FIELDS):
            with self.subTest(field=field):
                values = EVENT.split(",")
                values[index] = " "
                self.rejected(f"{HEADER}\n{','.join(values)}", f"Line 2, field {field}")

    def test_duplicate_identifier(self):
        self.rejected(f"{HEADER}\n{EVENT}\n{EVENT}", "Line 3, field event_id: duplicate")

    def test_invalid_severity(self):
        self.rejected(f"{HEADER}\n{EVENT.replace(',low,', ',critical,')}", "field severity")

    def test_invalid_decision(self):
        self.rejected(f"{HEADER}\n{EVENT.replace(',allow', ',skip')}", "field decision")

    def test_unclosed_quote(self):
        self.rejected(f'{HEADER}\n"0001', "Malformed CSV")

    def test_wrong_row_length(self):
        self.rejected(f"{HEADER}\n{EVENT},extra", "Line 2: expected 6 fields")

    def test_identifier_and_event_decision_preserved(self):
        row, = validate(*read_csv(f"{HEADER}\n{EVENT}".encode()))
        self.assertEqual(row["event_id"], "0001")
        self.assertEqual((row["event_type"], row["decision"]), ("access_denied", "allow"))

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            result = subprocess.run(
                [sys.executable, "-m", "src.main", "--input", str(root / "missing.csv"),
                 "--output-dir", str(root / "output")], capture_output=True, text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("missing.csv", result.stderr)
            self.assertFalse((root / "output/asset-register.csv").exists())
            self.assertIn("rejected", (root / "output/evidence/execution-log.txt").read_text())
