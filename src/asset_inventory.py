from collections import Counter, defaultdict

from .validator import CATEGORIES

REGISTER_FIELDS = (
    "asset_id", "owner", "ownership_status", "services", "total_events",
    "high_severity_events", "medium_severity_events", "low_severity_events",
    "allowed_events", "denied_events", "review_events", "event_types",
    "source_event_ids", "data_source",
)


def distribution(rows, field):
    counts = Counter(row[field] for row in rows)
    categories = CATEGORIES.get(field, sorted(counts))
    return {value: counts[value] for value in categories}


def build_inventory(rows, source_name):
    rows = tuple(rows)
    groups = defaultdict(list)
    for row in rows:
        groups[row["asset"]].append(row)

    register = []
    for asset, events in sorted(groups.items()):
        severity = distribution(events, "severity")
        decisions = distribution(events, "decision")
        register.append({
            "asset_id": asset,
            "owner": "Not provided in source",
            "ownership_status": "Unverified",
            "services": "|".join(distribution(events, "service")),
            "total_events": len(events),
            "high_severity_events": severity["high"],
            "medium_severity_events": severity["medium"],
            "low_severity_events": severity["low"],
            "allowed_events": decisions["allow"],
            "denied_events": decisions["deny"],
            "review_events": decisions["review"],
            "event_types": "|".join(distribution(events, "event_type")),
            "source_event_ids": "|".join(event["event_id"] for event in events),
            "data_source": source_name,
        })

    summary = {
        "total_records": len(rows),
        "unique_assets": len(register),
        "unique_event_identifiers": len({row["event_id"] for row in rows}),
        "unique_services": len(distribution(rows, "service")),
        "missing_input_values": sum(not value.strip() for row in rows for value in row.values()),
        "verified_owners": sum(row["ownership_status"] == "Verified" for row in register),
        "unverified_owners": sum(row["ownership_status"] == "Unverified" for row in register),
    }
    for field in ("severity", "decision", "event_type", "service"):
        summary[f"{field}_distribution"] = distribution(rows, field)
    return register, summary
