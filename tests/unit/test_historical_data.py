import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

from immigration_sim.historical import (
    DataSource,
    HistoricalDataError,
    SourceCategory,
    SourceRegistry,
    ingest_invitation_csv,
    load_source_registry,
    save_source_registry,
    write_ingestion_report,
    write_processed_csv,
)
from immigration_sim.historical.__main__ import main as ingestion_cli_main
from immigration_sim.rules import VerificationStatus


CSV_HEADER = (
    "round_date,visa_subclass,occupation_code,occupation_name,"
    "minimum_points,invitation_count,tie_breaking_information\n"
)


def source_record(**changes):
    values = {
        "source_id": "HOME_AFFAIRS_ROUNDS",
        "source_name": "Department of Home Affairs",
        "source_category": SourceCategory.OFFICIAL_GOVERNMENT,
        "authority_level": 2,
        "title": "Invitation rounds outcomes",
        "url": "https://example.gov.au/invitation-rounds",
        "retrieved_at": datetime(2026, 12, 28, tzinfo=timezone.utc),
        "verification_status": VerificationStatus.PENDING,
        "notes": "Test source metadata; no official records are represented.",
    }
    values.update(changes)
    return DataSource(**values)


def make_registry():
    return SourceRegistry((source_record(),))


def test_source_registry_round_trips_and_rejects_conflicting_ids(tmp_path):
    registry_path = tmp_path / "source_registry.json"
    registry = make_registry()

    save_source_registry(registry, registry_path)

    assert load_source_registry(registry_path).sources == registry.sources
    with pytest.raises(HistoricalDataError, match="already registered"):
        registry.register(source_record(title="A different source"))


def test_repository_registry_registers_official_source_as_pending_only():
    registry_path = (
        Path(__file__).resolve().parents[2] / "data" / "source_registry.json"
    )
    sources = load_source_registry(registry_path).sources
    assert len(sources) == 1
    assert sources[0].source_id == "HOME_AFFAIRS_INVITATION_ROUNDS"
    assert sources[0].verification_status is VerificationStatus.PENDING
    assert "direct raw page retrieval was unavailable" in sources[0].notes


def test_ingestion_preserves_missing_values_provenance_and_raw_source(tmp_path):
    raw_path = tmp_path / "rounds.csv"
    raw_content = CSV_HEADER + "2025-06-01,189,,,,,\n"
    raw_path.write_text(raw_content, encoding="utf-8")

    report = ingest_invitation_csv(raw_path, make_registry(), "HOME_AFFAIRS_ROUNDS")
    record = report.records[0]

    assert record.round_date.isoformat() == "2025-06-01"
    assert record.visa_subclass == "189"
    assert record.minimum_points is None
    assert record.invitation_count is None
    assert record.source_row == 2
    assert record.verification_status is VerificationStatus.PENDING
    assert len(report.source_sha256) == 64
    assert report.is_publishable
    assert raw_path.read_text(encoding="utf-8") == raw_content

    processed_path = write_processed_csv(report, tmp_path / "processed" / "rounds.csv")
    with processed_path.open(encoding="utf-8", newline="") as stream:
        processed = next(csv.DictReader(stream))
    assert processed["minimum_points"] == ""
    assert processed["invitation_count"] == ""
    assert processed["source_sha256"] == report.source_sha256
    assert processed["source_row"] == "2"
    assert processed["verification_status"] == "pending"


def test_repository_archive_extract_uses_portable_report_path(monkeypatch, tmp_path):
    project_root = tmp_path / "project"
    extract_path = project_root / "archive" / "data" / "extracts" / "rounds.csv"
    extract_path.parent.mkdir(parents=True)
    extract_path.write_text(CSV_HEADER + "2025-06-01,189,,,,,\n", encoding="utf-8")
    monkeypatch.chdir(project_root)

    report = ingest_invitation_csv(
        extract_path,
        make_registry(),
        "HOME_AFFAIRS_ROUNDS",
    )

    assert report.raw_path == "archive/data/extracts/rounds.csv"


def test_ingestion_supports_source_specific_column_names(tmp_path):
    raw_path = tmp_path / "mapped.csv"
    raw_path.write_text(
        "Invitation date,visa_subclass\n2025-06-01,189\n",
        encoding="utf-8",
    )

    report = ingest_invitation_csv(
        raw_path,
        make_registry(),
        "HOME_AFFAIRS_ROUNDS",
        column_mapping={"round_date": "Invitation date"},
    )
    assert report.records[0].round_date.isoformat() == "2025-06-01"
    assert report.is_publishable


def test_validation_report_persists_provenance_and_quality_counts(tmp_path):
    raw_path = tmp_path / "rounds.csv"
    raw_path.write_text(CSV_HEADER + "2025-06-01,189,,,,,\n", encoding="utf-8")
    report = ingest_invitation_csv(raw_path, make_registry(), "HOME_AFFAIRS_ROUNDS")
    report_path = write_ingestion_report(report, tmp_path / "report.json")
    payload = json.loads(report_path.read_text(encoding="utf-8"))

    assert payload["source_id"] == "HOME_AFFAIRS_ROUNDS"
    assert payload["source_sha256"] == report.source_sha256
    assert payload["record_count"] == 1
    assert payload["missing_value_counts"]["minimum_points"] == 1
    assert payload["publishable"] is True
    with pytest.raises(FileExistsError):
        write_ingestion_report(report, report_path)


@pytest.mark.parametrize(
    ("row", "message"),
    [
        ("not-a-date,189,,,,,", "round_date"),
        ("2025-06-01,999,,,,,", "unsupported visa subclass"),
        ("2025-06-01,189,123,Occupation,65,10,", "six-digit code"),
        ("2025-06-01,189,,,, -1,", "invitation_count"),
    ],
)
def test_invalid_historical_rows_fail_with_row_context(tmp_path, row, message):
    raw_path = tmp_path / "invalid.csv"
    raw_path.write_text(CSV_HEADER + row + "\n", encoding="utf-8")

    with pytest.raises(HistoricalDataError, match=message):
        ingest_invitation_csv(raw_path, make_registry(), "HOME_AFFAIRS_ROUNDS")


def test_unmapped_columns_require_explicit_acknowledgement(tmp_path):
    raw_path = tmp_path / "extra.csv"
    raw_path.write_text(
        CSV_HEADER.rstrip("\n") + ",source_note\n2025-06-01,189,,,,,,snapshot\n",
        encoding="utf-8",
    )

    report = ingest_invitation_csv(raw_path, make_registry(), "HOME_AFFAIRS_ROUNDS")
    assert report.unmapped_columns == ("source_note",)
    assert not report.is_publishable
    with pytest.raises(HistoricalDataError, match="cannot be published"):
        write_processed_csv(report, tmp_path / "blocked.csv")

    acknowledged = ingest_invitation_csv(
        raw_path,
        make_registry(),
        "HOME_AFFAIRS_ROUNDS",
        ignored_columns=("source_note",),
    )
    assert acknowledged.is_publishable
    assert acknowledged.ignored_columns == ("source_note",)


def test_conflicting_rows_are_reported_and_not_published(tmp_path):
    raw_path = tmp_path / "conflict.csv"
    raw_path.write_text(
        CSV_HEADER
        + "2025-06-01,189,261111,Occupation,65,10,Equal date\n"
        + "2025-06-01,189,261111,Occupation,65,11,Equal date\n",
        encoding="utf-8",
    )

    report = ingest_invitation_csv(raw_path, make_registry(), "HOME_AFFAIRS_ROUNDS")

    assert len(report.conflicts) == 1
    assert report.conflicts[0].conflicting_fields == ("invitation_count",)
    assert not report.is_publishable
    report_path = write_ingestion_report(report, tmp_path / "conflict-report.json")
    conflict_payload = json.loads(report_path.read_text(encoding="utf-8"))
    assert conflict_payload["conflicts"][0]["conflicting_fields"] == ["invitation_count"]
    with pytest.raises(HistoricalDataError, match="reviewed"):
        write_processed_csv(report, tmp_path / "conflict-processed.csv")


def test_exact_duplicate_rows_are_flagged_without_silent_deduplication(tmp_path):
    row = "2025-06-01,189,261111,Occupation,65,10,Equal date\n"
    raw_path = tmp_path / "duplicate.csv"
    raw_path.write_text(CSV_HEADER + row + row, encoding="utf-8")

    report = ingest_invitation_csv(raw_path, make_registry(), "HOME_AFFAIRS_ROUNDS")

    assert len(report.records) == 2
    assert report.duplicate_groups == (
        (report.records[0].record_id, report.records[1].record_id),
    )
    assert not report.is_publishable


def test_processed_output_cannot_overwrite_raw_or_an_existing_snapshot(tmp_path):
    raw_path = tmp_path / "rounds.csv"
    raw_path.write_text(CSV_HEADER + "2025-06-01,189,,,,,\n", encoding="utf-8")
    report = ingest_invitation_csv(raw_path, make_registry(), "HOME_AFFAIRS_ROUNDS")

    with pytest.raises(HistoricalDataError, match="overwrite the raw source"):
        write_processed_csv(report, raw_path)
    processed_path = write_processed_csv(report, tmp_path / "processed.csv")
    with pytest.raises(FileExistsError, match="Refusing to overwrite"):
        write_processed_csv(report, processed_path)


def test_ingestion_cli_publishes_csv_and_quality_report(tmp_path, monkeypatch):
    registry_path = tmp_path / "registry.json"
    save_source_registry(make_registry(), registry_path)
    raw_path = tmp_path / "rounds.csv"
    raw_path.write_text(CSV_HEADER + "2025-06-01,189,,,,,\n", encoding="utf-8")
    processed_path = tmp_path / "processed" / "rounds.csv"
    report_path = tmp_path / "processed" / "rounds.report.json"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "historical",
            "--source-registry",
            str(registry_path),
            "--source-id",
            "HOME_AFFAIRS_ROUNDS",
            "--raw-csv",
            str(raw_path),
            "--processed-csv",
            str(processed_path),
            "--report-json",
            str(report_path),
        ],
    )

    assert ingestion_cli_main() == 0
    assert processed_path.exists()
    assert json.loads(report_path.read_text(encoding="utf-8"))["publishable"] is True
