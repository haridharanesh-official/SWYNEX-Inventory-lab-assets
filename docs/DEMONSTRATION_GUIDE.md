# Demonstration guide

**0:00–0:30.** Introduce SWYNEX Task 01. Explain that this local practice audit inventories three fictional assets from a 24-record, six-field event CSV.

**0:30–1:00.** Point out the source files and explain that SHA-256 checks verify input integrity. From the project root, run `python -m src.main` and show the accepted status and the three asset counts.

**1:00–1:40.** Open `output/asset-register.csv`. Walk through LAB-02's ten events and three services. Show the event IDs that link register rows back to the source. Explain that the source has no owner field, so all three ownership records are unverified.

**1:40–2:20.** Open `output/validation-results.csv` and `evidence/validation-log.txt`. Show the normal, empty and invalid-severity cases. Point to the rejection messages and checks showing the accepted output files retained the same hashes.

**2:20–2:40.** Open `output/audit-summary.json` to show how the counts reconcile to all 24 events. Close by pointing reviewers to the README commands and audit report.
