"""Render the reviewed MySQL/TiDB DDL to stdout without opening a connection."""

import argparse
from pathlib import Path
import re


def render(column_type):
    match = re.fullmatch(r"(tinyint|smallint|mediumint|int|bigint)(?:\([0-9]{1,2}\))?( unsigned)?",
                         column_type.strip().lower())
    if not match:
        raise ValueError("Supply the integer COLUMN_TYPE verified for documents.id.")
    kind, unsigned = match.groups()
    source = Path(__file__).resolve().parents[1] / "migrations" / "20261124_document_pdf_metadata.sql.in"
    return source.read_text(encoding="utf-8").replace("<DOCUMENT_ID_TYPE>", (kind + (unsigned or "")).upper())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("column_type")
    options = parser.parse_args()
    try:
        print(render(options.column_type), end="")
    except ValueError as error:
        parser.error(str(error))
