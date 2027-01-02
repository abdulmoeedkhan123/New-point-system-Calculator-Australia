"""CSV ingestion for published historical invitation data."""

import csv
import hashlib
import json
import re
from collections import defaultdict
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Mapping, Sequence

from .models import (
    DataConflict,
    HistoricalDataError,
    HistoricalInvitationRecord,
    IngestionReport,
)
from .registry import SourceRegistry

PROCESSING_VERSION = "1.0.0"
CANONICAL_FIELDS = (
    "round_date",
    "visa_subclass",
    "occupation_code",
    "occupation_name",
    "minimum_points",
    "invitation_count",
    "tie_breaking_information",
)
REQUIRED_FIELDS = ("round_date", "visa_subclass")
OPTIONAL_FIELDS = tuple(
    field for field in CANONICAL_FIELDS if field not in REQUIRED_FIELDS
)
SUPPORTED_SUBCLASSES = frozenset({"189", "190", "491"})
PROCESSED_FIELDS = (
    "record_id",
    *CANONICAL_FIELDS,
    "source_id",
    "source_row",
    "source_sha256",
    "verification_status",
    "processing_version",
    "processed_at",
    "ignored_columns",
)
_CONFLICT_VALUE_FIELDS = (
    "occupation_name",
    "invitation_count",
    "tie_breaking_information",
)


def ingest_invitation_csv(
    source_path: str | Path,
    registry: SourceRegistry,
    source_id: str,
    *,
    column_mapping: Mapping[str, str] | None = None,
    ignored_columns: Sequence[str] = (),
) -> IngestionReport:
    """Parse, normalize, and audit a CSV without modifying its raw source."""
    raw_path = Path(source_path)
    source = registry.get(source_id)
    mapping = dict(column_mapping or {})
    unknown_fields = set(mapping) - set(CANONICAL_FIELDS)
    if unknown_fields:
        raise HistoricalDataError(
            "Unsupported canonical column mapping: "
            + ", ".join(sorted(unknown_fields))
        )
    source_columns = {
        field: mapping.get(field, field)
        for field in CANONICAL_FIELDS
    }
    if len(set(source_columns.values())) != len(source_columns):
        raise HistoricalDataError("Each canonical field must map to a distinct CSV column.")

    source_sha256 = _sha256_file(raw_path)
    with raw_path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        headers = reader.fieldnames
        if not headers:
            raise HistoricalDataError("CSV must include a header row.")
        if len(headers) != len(set(headers)):
            raise HistoricalDataError("CSV contains duplicate column names.")

        missing_headers = [
            source_columns[field]
            for field in REQUIRED_FIELDS
            if source_columns[field] not in headers
        ]
        missing_mapped_headers = [
            column for column in mapping.values() if column not in headers
        ]
        if missing_headers or missing_mapped_headers:
            raise HistoricalDataError(
                "CSV is missing mapped columns: "
                + ", ".join(sorted(set(missing_headers + missing_mapped_headers)))
            )

        mapped_headers = set(source_columns.values())
        ignored = set(ignored_columns)
        unknown_ignored = ignored - set(headers)
        if unknown_ignored:
            raise HistoricalDataError(
                "Cannot ignore columns absent from the CSV: "
                + ", ".join(sorted(unknown_ignored))
            )
        mapped_and_ignored = mapped_headers & ignored
        if mapped_and_ignored:
            raise HistoricalDataError(
                "Columns cannot be both mapped and ignored: "
                + ", ".join(sorted(mapped_and_ignored))
            )
        unmapped_columns = tuple(
            header
            for header in headers
            if header not in mapped_headers and header not in ignored
        )
        records: list[HistoricalInvitationRecord] = []
        missing_counts = {field: 0 for field in OPTIONAL_FIELDS}

        for source_row, row in enumerate(reader, start=2):
            if None in row:
                raise HistoricalDataError(
                    f"CSV row {source_row} contains more values than its header."
                )
            if not any(_cell(row, column) for column in mapped_headers):
                raise HistoricalDataError(f"CSV row {source_row} is blank.")

            round_date = _parse_round_date(
                _cell(row, source_columns["round_date"]),
                source_row,
            )
            visa_subclass = _required_cell(
                _cell(row, source_columns["visa_subclass"]),
                "visa_subclass",
                source_row,
            )
            if visa_subclass not in SUPPORTED_SUBCLASSES:
                raise HistoricalDataError(
                    f"CSV row {source_row} has unsupported visa subclass "
                    f"{visa_subclass!r}; supported values are 189, 190, and 491."
                )

            values: dict[str, str | int | None] = {}
            for field in OPTIONAL_FIELDS:
                raw_value = _cell(row, source_columns[field])
                if raw_value is None:
                    missing_counts[field] += 1
                    values[field] = None
                elif field in ("minimum_points", "invitation_count"):
                    values[field] = _parse_nonnegative_integer(
                        raw_value,
                        field,
                        source_row,
                    )
                elif field == "occupation_code":
                    values[field] = _parse_occupation_code(raw_value, source_row)
                else:
                    values[field] = raw_value

            records.append(
                HistoricalInvitationRecord(
                    record_id=f"{source_id}:{source_sha256[:12]}:{source_row}",
                    round_date=round_date,
                    visa_subclass=visa_subclass,
                    occupation_code=_optional_string(values["occupation_code"]),
                    occupation_name=_optional_string(values["occupation_name"]),
                    minimum_points=_optional_integer(values["minimum_points"]),
                    invitation_count=_optional_integer(values["invitation_count"]),
                    tie_breaking_information=_optional_string(
                        values["tie_breaking_information"]
                    ),
                    source_id=source_id,
                    source_row=source_row,
                    source_sha256=source_sha256,
                    verification_status=source.verification_status,
                )
            )

    duplicate_groups, conflicts = audit_records(records)
    return IngestionReport(
        raw_path=_portable_source_path(raw_path),
        source=source,
        source_sha256=source_sha256,
        processed_at=datetime.now(timezone.utc),
        records=tuple(records),
        missing_value_counts=tuple(sorted(missing_counts.items())),
        unmapped_columns=unmapped_columns,
        ignored_columns=tuple(sorted(ignored)),
        duplicate_groups=duplicate_groups,
        conflicts=conflicts,
    )


def audit_records(
    records: Sequence[HistoricalInvitationRecord],
) -> tuple[tuple[tuple[str, ...], ...], tuple[DataConflict, ...]]:
    """Identify exact duplicates and contradictory values across source records."""
    grouped: dict[
        tuple[date, str, str | None, int | None],
        list[HistoricalInvitationRecord],
    ] = defaultdict(list)
    for record in records:
        key = (
            record.round_date,
            record.visa_subclass,
            record.occupation_code,
            record.minimum_points,
        )
        grouped[key].append(record)

    duplicates: list[tuple[str, ...]] = []
    conflicts: list[DataConflict] = []
    for key, group in grouped.items():
        if len(group) < 2:
            continue
        differing_fields = tuple(
            field
            for field in _CONFLICT_VALUE_FIELDS
            if len({getattr(record, field) for record in group}) > 1
        )
        record_ids = tuple(record.record_id for record in group)
        if differing_fields:
            conflicts.append(
                DataConflict(key, record_ids, differing_fields)
            )
        else:
            duplicates.append(record_ids)
    return tuple(duplicates), tuple(conflicts)


def write_processed_csv(report: IngestionReport, output_path: str | Path) -> Path:
    """Write a new canonical snapshot only when the source passed data-quality checks."""
    if not report.is_publishable:
        problems = []
        if not report.records:
            problems.append("no records")
        if report.unmapped_columns:
            problems.append("unmapped columns: " + ", ".join(report.unmapped_columns))
        if report.duplicate_groups:
            problems.append(f"{len(report.duplicate_groups)} duplicate group(s)")
        if report.conflicts:
            problems.append(f"{len(report.conflicts)} conflict(s)")
        raise HistoricalDataError(
            "Processed data cannot be published until issues are reviewed: "
            + "; ".join(problems)
            + "."
        )

    processed_path = Path(output_path)
    if processed_path.resolve() == Path(report.raw_path).resolve():
        raise HistoricalDataError("Processed output must not overwrite the raw source.")
    if processed_path.exists():
        raise FileExistsError(f"Refusing to overwrite processed snapshot: {processed_path}")

    processed_path.parent.mkdir(parents=True, exist_ok=True)
    with processed_path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=PROCESSED_FIELDS)
        writer.writeheader()
        for record in report.records:
            writer.writerow(
                {
                    "record_id": record.record_id,
                    "round_date": record.round_date.isoformat(),
                    "visa_subclass": record.visa_subclass,
                    "occupation_code": record.occupation_code,
                    "occupation_name": record.occupation_name,
                    "minimum_points": record.minimum_points,
                    "invitation_count": record.invitation_count,
                    "tie_breaking_information": record.tie_breaking_information,
                    "source_id": record.source_id,
                    "source_row": record.source_row,
                    "source_sha256": report.source_sha256,
                    "verification_status": record.verification_status.value,
                    "processing_version": PROCESSING_VERSION,
                    "processed_at": report.processed_at.isoformat(),
                    "ignored_columns": json.dumps(report.ignored_columns),
                }
            )
    return processed_path


def write_ingestion_report(report: IngestionReport, output_path: str | Path) -> Path:
    """Persist the validation result without discarding conflicted source rows."""
    report_path = Path(output_path)
    if report_path.resolve() == Path(report.raw_path).resolve():
        raise HistoricalDataError("Validation report must not overwrite the raw source.")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema_version": 1,
        "source_id": report.source.source_id,
        "source_url": report.source.url,
        "source_verification_status": report.source.verification_status.value,
        "raw_path": report.raw_path,
        "source_sha256": report.source_sha256,
        "processed_at": report.processed_at.isoformat(),
        "processing_version": PROCESSING_VERSION,
        "record_count": len(report.records),
        "missing_value_counts": dict(report.missing_value_counts),
        "unmapped_columns": list(report.unmapped_columns),
        "ignored_columns": list(report.ignored_columns),
        "duplicate_groups": [list(group) for group in report.duplicate_groups],
        "conflicts": [
            {
                "record_key": [
                    value.isoformat() if isinstance(value, date) else value
                    for value in conflict.record_key
                ],
                "record_ids": list(conflict.record_ids),
                "conflicting_fields": list(conflict.conflicting_fields),
            }
            for conflict in report.conflicts
        ],
        "publishable": report.is_publishable,
    }
    with report_path.open("x", encoding="utf-8") as stream:
        json.dump(payload, stream, indent=2)
        stream.write("\n")
    return report_path


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _cell(row: dict[str | None, str | None], column: str) -> str | None:
    value = row.get(column)
    return value.strip() if value is not None and value.strip() else None


def _required_cell(value: str | None, field: str, row: int) -> str:
    if value is None:
        raise HistoricalDataError(f"CSV row {row} is missing required field {field!r}.")
    return value


def _parse_round_date(value: str | None, row: int) -> date:
    if value is None or re.fullmatch(r"\d{4}-\d{2}-\d{2}", value) is None:
        raise HistoricalDataError(
            f"CSV row {row} has an invalid round_date; expected YYYY-MM-DD."
        )
    try:
        return date.fromisoformat(value)
    except ValueError as error:
        raise HistoricalDataError(
            f"CSV row {row} has an invalid round_date: {value!r}."
        ) from error


def _parse_nonnegative_integer(value: str, field: str, row: int) -> int:
    if re.fullmatch(r"\d+", value) is None:
        raise HistoricalDataError(
            f"CSV row {row} has an invalid {field}; expected a non-negative integer."
        )
    return int(value)


def _parse_occupation_code(value: str, row: int) -> str:
    if re.fullmatch(r"\d{6}", value) is None:
        raise HistoricalDataError(
            f"CSV row {row} has an invalid occupation_code; expected a six-digit code."
        )
    return value


def _optional_string(value: str | int | None) -> str | None:
    if value is None:
        return None
    if isinstance(value, int):
        return str(value)
    return value


def _optional_integer(value: str | int | None) -> int | None:
    return value if isinstance(value, int) else None


def _portable_source_path(path: Path) -> str:
    resolved = path.resolve()
    try:
        return resolved.relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        return str(resolved)
