"""Run the three submitted CLI cases and populate the supplied template."""
import csv
import json
import subprocess
import sys
import unittest

from src.main import ROOT, save, sha256
from tests.test_inventory import SOURCE, verify_outputs

OUTPUT = ROOT / "output"
EVIDENCE = ROOT / "evidence"
WORKING = ROOT / "data/working/working-data.csv"
TEST_DATA = ROOT / "data/synthetic-tests"


def protected_state():
    paths = (OUTPUT / "asset-register.csv", OUTPUT / "audit-summary.json",
             WORKING, EVIDENCE / "input-integrity.txt")
    return {path.name: sha256(path.read_bytes()) for path in paths}


def execute(input_path):
    arguments = [
        "-m", "src.main", "--input", input_path.relative_to(ROOT).as_posix(),
        "--output-dir", "output",
    ]
    result = subprocess.run(
        [sys.executable, *arguments], cwd=ROOT, capture_output=True, text=True,
    )
    transcript = f"python {' '.join(arguments)}\nExit code: {result.returncode}\n"
    return result, transcript + result.stdout + result.stderr


def main():
    with (ROOT / "source/validation-template.csv").open(
        encoding="utf-8-sig", newline=""
    ) as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames
        rows = {row["test_id"]: row for row in reader}
    if list(rows) != ["T01", "T02", "T03"]:
        raise ValueError("Unexpected validation template test IDs.")

    sources = {path: sha256(path.read_bytes()) for path in (ROOT / "source").iterdir()}
    tests = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=ROOT, capture_output=True, text=True,
    )
    sections = ["python -m unittest discover -s tests -v\n"
                f"Exit code: {tests.returncode}\n{tests.stdout}{tests.stderr}"]
    result, transcript = execute(SOURCE)
    normal_passed = False
    snapshot = None
    if result.returncode == 0:
        try:
            verify_outputs(unittest.TestCase(), SOURCE, OUTPUT, WORKING)
            if sha256(SOURCE.read_bytes()) != sources[SOURCE]:
                raise AssertionError("Source hash changed.")
            snapshot = protected_state()
        except (AssertionError, OSError, ValueError) as exc:
            observed = f"Exit 0. Output verification failed: {exc}"
        else:
            summary = json.loads((OUTPUT / "audit-summary.json").read_text(encoding="utf-8"))
            observed = (f"Exit 0. {summary['total_records']} records and {summary['unique_assets']} "
                        "assets verified. Per-asset counts and all event IDs matched. "
                        "Working copy byte-identical. Original input SHA-256 matched.")
            normal_passed = True
    else:
        observed = f"Exit {result.returncode}. {result.stderr.strip()}"
    results = {"T01": ("24 records, 3 assets and register rows, correct per-asset counts, "
                       "complete records and unchanged input.", observed, normal_passed)}
    sections.append(f"T01\n{transcript}\n{observed}\n")

    for test_id, filename, diagnostic, expected in (
        ("T02", "empty-input.csv", "Empty input file.",
         "Reject empty input with a clear message and nonzero exit. Keep valid outputs."),
        ("T03", "invalid-input.csv", "Line 2, field severity: invalid value 'critical'.",
         "Reject invalid severity with line and field. Keep valid outputs."),
    ):
        result, transcript = execute(TEST_DATA / filename)
        unchanged = snapshot is not None and protected_state() == snapshot
        logged = diagnostic in (EVIDENCE / "execution-log.txt").read_text(encoding="utf-8")
        observed = (f"Exit {result.returncode}. {result.stderr.strip().replace(chr(10), ' ')} "
                    f"Valid artifacts unchanged: {unchanged}. Diagnostic logged: {logged}.")
        passed = (result.returncode != 0 and diagnostic in result.stderr
                  and "Accepted" not in result.stdout and unchanged and logged)
        results[test_id] = (expected, observed, passed)
        sections.append(f"{test_id}\n{transcript}\n{observed}\n")
    integrity_ok = all(sha256(path.read_bytes()) == digest for path, digest in sources.items())
    sections.append(f"All six source hashes unchanged across suite: {integrity_ok}\n")
    sections.extend(f"{digest}  source/{path.name}\n" for path, digest in sorted(sources.items()))
    save(EVIDENCE / "validation-log.txt", lambda stream: stream.write("\n".join(sections)))

    for test_id, (expected, observed, passed) in results.items():
        rows[test_id].update(expected=expected, observed=observed,
                             pass_fail="PASS" if passed else "FAIL",
                             evidence=f"evidence/validation-log.txt ({test_id})")
        print(f"{test_id}: {rows[test_id]['pass_fail']} - {observed}")

    def write_results(stream):
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows.values())

    save(OUTPUT / "validation-results.csv", write_results)
    return int(not (tests.returncode == 0 and integrity_ok
                   and all(result[2] for result in results.values())))


if __name__ == "__main__":
    raise SystemExit(main())
