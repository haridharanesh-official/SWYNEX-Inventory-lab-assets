# Audit report

## Executive summary and scope

This simulated Task 01 audit consolidates 24 fictional events into three traceable asset records. The audit used the supplied local dataset and labeled synthetic inputs for validation.

## Dataset and methodology

The CSV includes event ID, asset, service, severity, event type and decision. The application validates the structure and values, groups records by asset and writes the register and summary. SHA-256 checks confirm source integrity and a separate working copy preserves the original bytes.

## Inventory findings

| Asset | Services | Events | High | Medium | Low | Allow | Deny | Review |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| LAB-01 | Consultation, Installation | 8 | 3 | 3 | 2 | 1 | 2 | 5 |
| LAB-02 | Consultation, Installation, Repair | 10 | 4 | 0 | 6 | 5 | 1 | 4 |
| LAB-03 | Installation, Repair | 6 | 3 | 1 | 2 | 1 | 2 | 3 |
| Total | 3 distinct services | 24 | 10 | 4 | 10 | 7 | 5 | 12 |

There were 24 unique event IDs and zero missing input values. Services were Installation (9), Consultation (8) and Repair (7). Event types were configuration change (11), access denied (8) and login (5). Each distribution totals 24.

## Validation findings

The normal case verified the register, event IDs, summary and working copy. The empty and invalid-severity cases exited with code 1, logged the reason and preserved the accepted artifacts. See the [completed validation cases](../output/validation-results.csv), [automated and CLI transcript](../evidence/validation-log.txt) and [input hashes](../evidence/input-integrity.txt).

## Ownership and conclusion

The CSV and dictionary contain no owner field. All three assets are marked **Not provided in source** and **Unverified**. Event labels describe fictional records and establish neither attacks nor vulnerabilities. The [register](../output/asset-register.csv) and [summary](../output/audit-summary.json) reconcile to the supplied input.
