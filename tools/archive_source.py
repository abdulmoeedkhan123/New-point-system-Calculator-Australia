"""Archive a downloaded source file with provenance metadata."""

from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_ROOT = REPOSITORY_ROOT / "archive" / "data"
INDEX_PATH = ARCHIVE_ROOT / "index.json"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_index() -> dict[str, Any]:
    if not INDEX_PATH.exists():
        return {"schema_version": 1, "snapshots": []}
    payload = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    if (
        not isinstance(payload, dict)
        or payload.get("schema_version") != 1
        or not isinstance(payload.get("snapshots"), list)
    ):
        raise ValueError(f"Invalid archive index: {INDEX_PATH}")
    return payload


def archive_source(args: argparse.Namespace) -> Path:
    source_path = Path(args.file).resolve()
    if not source_path.is_file():
        raise FileNotFoundError(f"Source file does not exist: {source_path}")
    if not args.source_url.startswith(("https://", "http://")):
        raise ValueError("source_url must be an HTTP(S) URL")
    if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", args.source_id) is None:
        raise ValueError(
            "source_id must contain only letters, numbers, dots, underscores, or hyphens."
        )

    archived_at = args.archived_at or datetime.now(timezone.utc).isoformat()
    checksum = _sha256(source_path)
    snapshot_id = f"{args.source_id}-{checksum[:12]}"
    relative_path = Path("raw") / args.source_id / f"{snapshot_id}-{source_path.name}"
    archived_path = ARCHIVE_ROOT / relative_path
    try:
        archived_path.resolve().relative_to(ARCHIVE_ROOT.resolve())
    except ValueError as error:
        raise ValueError("Archived source path must remain under archive/data.") from error
    archived_path.parent.mkdir(parents=True, exist_ok=True)
    if archived_path.exists():
        if _sha256(archived_path) != checksum:
            raise FileExistsError(f"Archive path is occupied: {archived_path}")
    else:
        shutil.copyfile(source_path, archived_path)

    content_type = args.content_type or mimetypes.guess_type(source_path.name)[0]
    metadata = {
        "schema_version": 1,
        "snapshot_id": snapshot_id,
        "source_id": args.source_id,
        "title": args.title,
        "source_url": args.source_url,
        "archived_at": archived_at,
        "sha256": checksum,
        "size_bytes": source_path.stat().st_size,
        "content_type": content_type,
        "archived_path": relative_path.as_posix(),
        "verification_status": args.verification_status,
        "rules_version": args.rules_version,
        "notes": args.notes,
    }
    index = _load_index()
    snapshots = index["snapshots"]
    existing = next(
        (
            item
            for item in snapshots
            if item.get("snapshot_id") == snapshot_id
        ),
        None,
    )
    if existing is None:
        snapshots.append(metadata)
    else:
        immutable_fields = (
            "source_id",
            "title",
            "source_url",
            "sha256",
            "size_bytes",
            "content_type",
            "archived_path",
            "verification_status",
            "rules_version",
        )
        if any(existing.get(field) != metadata[field] for field in immutable_fields):
            raise ValueError(
                f"Snapshot {snapshot_id} is already archived with different metadata."
            )
        return archived_path
    INDEX_PATH.write_text(
        json.dumps(index, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return archived_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Preserve a downloaded rule/data source and record provenance."
    )
    parser.add_argument("--file", required=True, help="Downloaded source file")
    parser.add_argument("--source-id", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--source-url", required=True)
    parser.add_argument(
        "--verification-status",
        choices=("pending", "verified", "unverified", "superseded"),
        default="pending",
    )
    parser.add_argument("--rules-version")
    parser.add_argument("--content-type")
    parser.add_argument("--archived-at")
    parser.add_argument("--notes", default="")
    args = parser.parse_args()
    path = archive_source(args)
    print(path.relative_to(REPOSITORY_ROOT))


if __name__ == "__main__":
    main()
