import csv
import io


class InputError(ValueError):
    """The supplied CSV cannot be audited."""


def read_csv(raw):
    if not raw:
        raise InputError("Empty input file.")
    try:
        stream = io.StringIO(raw.decode("utf-8-sig"), newline="")
    except UnicodeDecodeError as exc:
        raise InputError("Input must be UTF-8 CSV.") from exc

    reader = csv.reader(stream, strict=True)
    try:
        header = next(reader, [])
        rows = []
        while True:
            line = reader.line_num + 1
            values = next(reader, None)
            if values is None:
                break
            rows.append((line, values))
    except csv.Error as exc:
        raise InputError(f"Malformed CSV at line {reader.line_num}: {exc}") from exc
    return header, rows
