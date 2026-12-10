# Inventory Lab Assets

SWYNEX Technologies Security Analyst Internship, Task 01

The supplied CSV lists individual events. This local Python tool turns those records into one traceable row per fictional asset, with services, counts and source event IDs. It validates the input and records evidence that reviewers can reproduce. The scope is an authorized, simulated practice audit using local files.

## Dataset and ownership

The supplied CSV contains 24 events with fields `event_id`, `asset`, `service`, `severity`, `event_type` and `decision`. Event IDs remain text. The CSV and data dictionary contain no owner field. Each register row records **Not provided in source** and **Unverified**. Severity and decision counts summarize fictional events.

## Clone the repository

```bash
git clone https://github.com/haridharanesh-official/SWYNEX-Inventory-lab-assets.git
cd SWYNEX-Inventory-lab-assets
```

## Architecture

The CLI in `src/main.py` coordinates input hashing, CSV parsing, validation, aggregation and output. The parser uses `csv`, path handling uses `pathlib`, and aggregation uses `collections`. The CLI uses `argparse`, `hashlib` and `logging`. Validation evidence combines `unittest` with three CLI runs.

## Setup and execution

Install a working Python 3.10 or later. The application uses only the standard library. Open the project root in VS Code, install its Python extension and use **Python: Select Interpreter** to select `.venv\Scripts\python.exe`.

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

```powershell
python -m src.main
python -m src.main --input source/practice-data.csv --output-dir output
python -m unittest discover -s tests -v
python -m tests.run_validation
```

The direct alternative works without activation.

```powershell
.\.venv\Scripts\python.exe -m src.main
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m tests.run_validation
```

On Linux, run these commands from the project root.

```bash
python3 --version
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m src.main
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m tests.run_validation
``` Run commands from the project root. A Git checkout needs authorized copies of the six supplied files in `source/` for full reproduction.

## Project structure and workflow

| Directory | Contents |
|---|---|
| `source/` | Task brief, learning guide, submission checklist, practice data, dictionary and validation template |
| `data/working/` | Byte-identical working copy |
| `data/synthetic-tests/` | Empty input and invalid severity fixtures |
| `src/` | CSV parser, validator, aggregation and CLI |
| `tests/` | Automated tests and validation evidence runner |
| `output/` | Register, summary and completed validation template |
| `evidence/` | Execution log, validation transcript and integrity record |
| `docs/` | Audit report, assumptions, methodology, checklist, demo and LinkedIn draft |

```mermaid
flowchart TD
    A[Original Input Dataset] --> B[Input Integrity Verification]
    B --> C[Working Copy]
    C --> D[CSV Validation]
    D --> E[Asset Identification]
    E --> F[Asset Aggregation]
    F --> G[Asset Register]
    G --> H[Audit Summary]
    H --> I[Validation Evidence]
    I --> J[Final Submission]
```

Validation reads the captured bytes before the program writes the durable working copy. A pipe separates multiple values in the register. Rejected inputs exit nonzero and preserve accepted outputs. With a custom output directory, its working copy and evidence are stored there. See the [assumptions](docs/ASSUMPTIONS.md) and [methodology](docs/METHODOLOGY.md).

## Inventory results

| Asset | Services | Events | High | Medium | Low | Allow | Deny | Review |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| LAB-01 | Consultation, Installation | 8 | 3 | 3 | 2 | 1 | 2 | 5 |
| LAB-02 | Consultation, Installation, Repair | 10 | 4 | 0 | 6 | 5 | 1 | 4 |
| LAB-03 | Installation, Repair | 6 | 3 | 1 | 2 | 1 | 2 | 3 |

The [asset register](output/asset-register.csv) accounts for all 24 events. The [audit summary](output/audit-summary.json) contains the reconciled distributions.

## Validation and evidence

The Windows verification run passed 15 automated tests and all three CLI cases. T01 accepted the original file and reconciled all events. T02 rejected the empty input. T03 rejected the synthetic invalid severity and identified the affected line and field. Both rejected runs preserved the accepted artifacts. Review the [validation results](output/validation-results.csv), [test transcript](evidence/validation-log.txt), [execution log](evidence/execution-log.txt) and [input integrity record](evidence/input-integrity.txt).

## GitHub preparation

Use repository name `SWYNEX-Inventory-lab-assets`. Suggested description: Python-based simulated cybersecurity asset inventory and audit system developed for SWYNEX Security Analyst Internship Task 01, including input validation, asset register generation and reproducible audit evidence.

The ignore rules keep the six supplied files and their byte-identical working copy local. Confirm redistribution permission and review derived artifacts before public sharing. [SWYNEX Terms & Conditions](https://swynex.com/terms)

```bash
git init
git status --short --ignored
git add .
git status
git diff --cached --stat
git commit -m "Complete SWYNEX Task 01 asset inventory and validation"
git branch -M main
```

## Conclusion

The audit delivers an event-traceable register for three fictional assets and documents the ownership gap. See the [report](docs/AUDIT_REPORT.md), [submission checklist](docs/SUBMISSION_CHECKLIST.md), [demonstration guide](docs/DEMONSTRATION_GUIDE.md) and [LinkedIn draft](docs/LINKEDIN_POST.md).

## Author

Hari Dharanesh ([GitHub](https://github.com/haridharanesh-official))
