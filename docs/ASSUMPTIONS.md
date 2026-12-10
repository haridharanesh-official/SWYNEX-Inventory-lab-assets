# Assumptions

## Source requirements

The task brief calls for a fictional asset and owner register, validation evidence, and a reproducible workflow. The learning guide requires a separate working copy and three observed validation cases. The data dictionary defines the six supplied fields and specifies that event IDs remain text. The supplied validation template defines the report columns and case IDs.

## Implementation decisions

- Read UTF-8 CSV with an optional BOM and accept the six exact headers in any order. Reject duplicate or extra columns, wrong row lengths, malformed quoting and blank required values.
- Treat whitespace-only values as missing. Preserve accepted values, letter case and leading zeroes. Require exact, unique event IDs.
- Use the observed severity and decision categories as case-sensitive constraints for this practice dataset. Asset, service and event type values come from the input. Preserve access-denied events with allow decisions.
- Use a pipe between multiple services, event types and event IDs. Reject embedded pipes in those three input fields so the output remains unambiguous. Sort assets, services and event types alphabetically. Keep event IDs in source order within each asset.
- Keep a byte-for-byte working copy. Validation errors are logged and leave existing register, summary, working copy and successful integrity evidence in place.

## Dataset limitations

The input and dictionary contain no owner field. Each owner is recorded as “Not provided in source” and each ownership status as “Unverified.” Severity and decision summarize event labels in the fictional dataset. The audit makes no claim about actual attacks, vulnerabilities or asset security status.
