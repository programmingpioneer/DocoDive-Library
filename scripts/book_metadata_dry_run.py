"""Plan metadata work from a bounded, sanitized manifest. No database or R2 client."""

import argparse
import json
from pathlib import Path


MAX_MANIFEST_BYTES = 256 * 1024
MAX_ROWS = 1000
MAX_BATCH = 100
FLAGS = ("approved", "managed_pdf", "current_analysis", "has_manual_values")


def plan_batch(rows, *, after=0, upper=None, batch_size=25):
    if not isinstance(rows, list) or len(rows) > MAX_ROWS:
        raise ValueError("Use a bounded array of at most 1,000 manifest records.")
    if not (type(after) is int and 0 <= after < 2**63 and type(batch_size) is int and 1 <= batch_size <= MAX_BATCH):
        raise ValueError("Use a nonnegative cursor and a batch size between 1 and 100.")
    by_id = {}
    for row in rows:
        if (not isinstance(row, dict) or set(row) != {"id", "status", *FLAGS}
                or type(row["id"]) is not int or not 0 < row["id"] < 2**63
                or (row["status"] is not None and not isinstance(row["status"], str))
                or any(type(row[flag]) is not bool for flag in FLAGS)
                or row["id"] in by_id):
            raise ValueError("The manifest must contain distinct book IDs, statuses and boolean flags only.")
        by_id[row["id"]] = row

    if upper is None:
        upper = max(by_id, default=after)
    if type(upper) is not int or not after <= upper < 2**63:
        raise ValueError("The upper bound must be an integer at or above the cursor.")
    ids = sorted(book_id for book_id in by_id if after < book_id <= upper)
    page = ids[:batch_size]
    actions = []
    for book_id in page:
        row = by_id[book_id]
        eligible = ((row["approved"] and row["status"] in (None, "approved"))
                    or (not row["approved"] and row["status"] == "pending"))
        if not eligible:
            action = "skip_status"
        elif not row["managed_pdf"]:
            action = "skip_unconfirmed_pdf"
        elif row["current_analysis"]:
            action = "skip_current_revision"
        else:
            action = "would_queue"
        actions.append(dict(id=book_id, action=action, preserve_manual=row["has_manual_values"]))
    return dict(dry_run=True, upper=upper, next_after=page[-1] if page else after,
                done=len(ids) <= batch_size, records=actions)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="Disposable or separately authorized sanitized JSON manifest")
    parser.add_argument("--after", type=int, default=0)
    parser.add_argument("--upper", type=int)
    parser.add_argument("--batch-size", type=int, default=25)
    args = parser.parse_args()
    try:
        with args.manifest.open("rb") as source:
            contents = source.read(MAX_MANIFEST_BYTES + 1)
        if len(contents) > MAX_MANIFEST_BYTES:
            raise ValueError("The manifest exceeds the dry-run size limit.")
        report = plan_batch(json.loads(contents), after=args.after, upper=args.upper, batch_size=args.batch_size)
    except (OSError, RecursionError, ValueError):
        parser.exit(2, "Could not plan metadata work. Verify the manifest and cursor options.\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
