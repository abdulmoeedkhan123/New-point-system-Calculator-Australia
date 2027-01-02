from argparse import Namespace
import json

import pytest

from tools import archive_source


def test_archive_source_preserves_file_checksum_and_provenance(
    tmp_path,
    monkeypatch,
) -> None:
    archive_root = tmp_path / "archive" / "data"
    index_path = archive_root / "index.json"
    source = tmp_path / "source.txt"
    source.write_text("official source content\n", encoding="utf-8")
    monkeypatch.setattr(archive_source, "ARCHIVE_ROOT", archive_root)
    monkeypatch.setattr(archive_source, "INDEX_PATH", index_path)

    args = Namespace(
        file=str(source),
        source_id="TEST_SOURCE",
        title="Test official source",
        source_url="https://example.gov/source",
        verification_status="verified",
        rules_version="TEST-RULES-1",
        content_type="text/plain",
        archived_at="2027-01-02T00:00:00+00:00",
        notes="Test archive.",
    )
    archived_path = archive_source.archive_source(args)

    assert archived_path.read_text(encoding="utf-8") == source.read_text(
        encoding="utf-8"
    )
    index = json.loads(index_path.read_text(encoding="utf-8"))
    entry = index["snapshots"][0]
    assert entry["snapshot_id"].startswith("TEST_SOURCE-")
    assert entry["sha256"] == archive_source._sha256(archived_path)
    assert entry["archived_path"].endswith("source.txt")
    assert entry["verification_status"] == "verified"

    repeated = archive_source.archive_source(
        Namespace(**{**vars(args), "archived_at": "2027-01-03T00:00:00+00:00"})
    )
    repeated_index = json.loads(index_path.read_text(encoding="utf-8"))
    assert repeated == archived_path
    assert len(repeated_index["snapshots"]) == 1


@pytest.mark.parametrize("source_id", ["../outside", "/absolute", "nested/source"])
def test_archive_source_rejects_unsafe_source_ids(
    tmp_path,
    monkeypatch,
    source_id: str,
) -> None:
    source = tmp_path / "source.txt"
    source.write_text("source\n", encoding="utf-8")
    monkeypatch.setattr(
        archive_source,
        "ARCHIVE_ROOT",
        tmp_path / "archive" / "data",
    )
    monkeypatch.setattr(
        archive_source,
        "INDEX_PATH",
        tmp_path / "archive" / "data" / "index.json",
    )

    with pytest.raises(ValueError, match="source_id"):
        archive_source.archive_source(
            Namespace(
                file=str(source),
                source_id=source_id,
                title="Unsafe",
                source_url="https://example.gov/source",
                verification_status="pending",
                rules_version=None,
                content_type=None,
                archived_at=None,
                notes="",
            )
        )
