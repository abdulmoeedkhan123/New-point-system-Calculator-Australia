"""Command-line entry point for invitation data ingestion."""

import argparse
import sys
from pathlib import Path

from .ingestion import (
    ingest_invitation_csv,
    write_ingestion_report,
    write_processed_csv,
)
from .models import HistoricalDataError
from .registry import load_source_registry


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate and normalize a published historical invitation CSV."
    )
    parser.add_argument(
        "--source-registry",
        type=Path,
        default=Path("data/source_registry.json"),
    )
    parser.add_argument("--source-id", required=True)
    parser.add_argument("--raw-csv", type=Path, required=True)
    parser.add_argument("--processed-csv", type=Path, required=True)
    parser.add_argument(
        "--report-json",
        type=Path,
        help="Validation report path; defaults to <processed-csv>.report.json.",
    )
    parser.add_argument(
        "--map-column",
        action="append",
        default=[],
        metavar="FIELD=HEADER",
        help="Map a canonical field name to a source CSV header; repeat as needed.",
    )
    parser.add_argument(
        "--ignore-column",
        action="append",
        default=[],
        metavar="HEADER",
        help="Explicitly omit a source column from normalized output.",
    )
    args = parser.parse_args()

    column_mapping: dict[str, str] = {}
    for item in args.map_column:
        if "=" not in item:
            parser.error(f"Invalid --map-column {item!r}; expected FIELD=HEADER.")
        field, header = item.split("=", maxsplit=1)
        if not field or not header or field in column_mapping:
            parser.error(f"Invalid or duplicate --map-column {item!r}.")
        column_mapping[field] = header

    try:
        registry = load_source_registry(args.source_registry)
        report = ingest_invitation_csv(
            args.raw_csv,
            registry,
            args.source_id,
            column_mapping=column_mapping,
            ignored_columns=args.ignore_column,
        )
        report_path = args.report_json or Path(
            str(args.processed_csv) + ".report.json"
        )
        if report_path.resolve() == args.processed_csv.resolve():
            parser.error("Validation report and processed CSV paths must differ.")
        write_ingestion_report(report, report_path)
    except (HistoricalDataError, OSError, UnicodeDecodeError) as error:
        parser.error(str(error))

    print(f"Source: {report.source.source_name} — {report.source.title}")
    print(f"Validation report: {report_path}")
    print(f"Rows parsed: {len(report.records)}")
    print(f"Raw SHA-256: {report.source_sha256}")
    print(f"Missing optional values: {dict(report.missing_value_counts)}")
    if report.unmapped_columns:
        print("Unmapped columns: " + ", ".join(report.unmapped_columns))
    if report.duplicate_groups:
        for record_ids in report.duplicate_groups:
            print("Duplicate records requiring review: " + ", ".join(record_ids))
    if report.conflicts:
        for conflict in report.conflicts:
            print(
                f"Conflict in {conflict.record_key}: "
                f"{', '.join(conflict.conflicting_fields)}; "
                f"records {', '.join(conflict.record_ids)}"
            )
    if not report.records:
        print("No invitation records were found.")
    if not report.is_publishable:
        return 2

    try:
        processed_path = write_processed_csv(report, args.processed_csv)
    except (HistoricalDataError, OSError) as error:
        parser.error(str(error))
    print(f"Processed snapshot: {processed_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
