import argparse
import csv
import hashlib
import json
import logging
from contextlib import closing
from pathlib import Path
from tempfile import NamedTemporaryFile

from .asset_inventory import REGISTER_FIELDS, build_inventory
from .data_loader import InputError, read_csv
from .validator import validate

ROOT = Path(__file__).resolve().parents[1]


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, write, *, binary=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    options = {} if binary else {"encoding": "utf-8", "newline": ""}
    with NamedTemporaryFile(
        mode="wb" if binary else "w", dir=path.parent, delete=False, **options
    ) as stream:
        temporary = Path(stream.name)
        try:
            write(stream)
        except BaseException:
            stream.close()
            temporary.unlink(missing_ok=True)
            raise
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def write_register(stream, register):
    writer = csv.DictWriter(stream, fieldnames=REGISTER_FIELDS)
    writer.writeheader()
    writer.writerows(register)


def ensure_separate(input_path, destinations):
    for destination in destinations:
        if destination.resolve() == input_path.resolve() or (
            destination.exists() and input_path.exists() and destination.samefile(input_path)
        ):
            raise InputError(f"Input overlaps an output or evidence file: {destination.name}.")


def audit(input_path, output_dir, working, integrity):
    raw = input_path.read_bytes()
    before = sha256(raw)
    rows = validate(*read_csv(raw))
    register, summary = build_inventory(rows, input_path.name)
    after = sha256(input_path.read_bytes())
    if before != after:
        raise InputError("Input changed during the audit.")
    save(working, lambda stream: stream.write(raw), binary=True)
    save(integrity, lambda stream: stream.write(
        f"Input: {input_path.name}\nBefore SHA-256: {before}\n"
        f"After SHA-256:  {after}\nWorking copy SHA-256: {sha256(working.read_bytes())}\n"
    ))
    register_path = output_dir / "asset-register.csv"
    summary_path = output_dir / "audit-summary.json"
    save(register_path, lambda stream: write_register(stream, register))
    save(summary_path, lambda stream: stream.write(json.dumps(summary, indent=2) + "\n"))
    return register, summary, (register_path, summary_path)


def main(argv=None):
    parser = argparse.ArgumentParser(description="SWYNEX simulated lab asset audit")
    parser.add_argument("--input", type=Path, default=ROOT / "source/practice-data.csv")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "output")
    args = parser.parse_args(argv)
    output = args.output_dir.resolve()
    if output == ROOT / "output":
        evidence = ROOT / "evidence"
        working = ROOT / "data/working/working-data.csv"
    else:
        evidence = output / "evidence"
        working = output / "working-data.csv"
    log = evidence / "execution-log.txt"
    integrity = evidence / "input-integrity.txt"
    destinations = (log, integrity, working, output / "asset-register.csv", output / "audit-summary.json")
    try:
        ensure_separate(args.input, destinations)
        evidence.mkdir(parents=True, exist_ok=True)
        with closing(logging.FileHandler(log, encoding="utf-8")) as handler:
            handler.setFormatter(logging.Formatter("%(levelname)s %(message)s"))
            logger = logging.getLogger("swynex.audit")
            logger.setLevel(logging.INFO)
            logger.addHandler(handler)
            try:
                register, summary, paths = audit(args.input, output, working, integrity)
                logger.info("%s accepted: %d records, %d assets. SHA-256 matched.",
                            args.input.name, summary["total_records"], summary["unique_assets"])
            except (InputError, OSError) as exc:
                logger.error("%s rejected: %s", args.input.name, exc)
                raise
            finally:
                logger.removeHandler(handler)
    except (InputError, OSError) as exc:
        parser.exit(1, f"Dataset Status: Rejected\nValidation error: {exc}\n")

    line = "=" * 50
    print(f"{line}\n      SWYNEX - AUTHORIZED PRACTICE LAB AUDIT")
    print(f"            TASK 01: INVENTORY LAB ASSETS\n{line}\n")
    print("Scope                : Simulated practice")
    print("Dataset Status       : Accepted")
    for title, key in (
        ("Total Records", "total_records"), ("Unique Assets", "unique_assets"),
        ("Verified Owners", "verified_owners"), ("Unverified Owners", "unverified_owners"),
    ):
        print(f"{title:21}: {summary[key]}")
    print("\nASSET INVENTORY\n" + "-" * 50)
    for row in register:
        print(f'{row["asset_id"]}  {row["total_events"]} events  {row["services"].replace("|", ", ")}')
    print("\nVALIDATION STATUS\n" + "-" * 50)
    print("CSV checks passed. Input SHA-256 matched before and after processing.")
    print("\nOUTPUT FILES\n" + "-" * 50)
    for path in (*paths, working, integrity, log):
        print(path)
    print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
