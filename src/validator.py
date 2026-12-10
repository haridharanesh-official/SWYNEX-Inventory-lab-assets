from .data_loader import InputError

FIELDS = ("event_id", "asset", "service", "severity", "event_type", "decision")
CATEGORIES = {
    "severity": ("high", "medium", "low"),
    "decision": ("allow", "deny", "review"),
}


def validate(header, records):
    missing = sorted(set(FIELDS) - set(header))
    unexpected = sorted(set(header) - set(FIELDS))
    if missing or unexpected or len(header) != len(FIELDS):
        raise InputError(
            f"Line 1: invalid header (missing={missing}, unexpected={unexpected}, "
            f"duplicate columns={len(header) != len(set(header))})."
        )
    if not records:
        raise InputError("Header-only input: no event records.")

    rows = []
    seen = set()
    for line, values in records:
        if len(values) != len(header):
            raise InputError(f"Line {line}: expected {len(header)} fields, got {len(values)}.")
        row = dict(zip(header, values))
        for field, value in row.items():
            if not value.strip():
                raise InputError(f"Line {line}, field {field}: missing value.")
            if field in ("service", "event_type", "event_id") and "|" in value:
                raise InputError(f"Line {line}, field {field}: reserved separator '|'.")
        for field, allowed in CATEGORIES.items():
            if row[field] not in allowed:
                raise InputError(f"Line {line}, field {field}: invalid value {row[field]!r}.")
        event_id = row["event_id"]
        if event_id in seen:
            raise InputError(f"Line {line}, field event_id: duplicate identifier {event_id!r}.")
        seen.add(event_id)
        rows.append(row)
    return rows
