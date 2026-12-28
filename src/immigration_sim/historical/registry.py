"""Persistence and lookup for historical-data source metadata."""

import json
from datetime import date, datetime
from pathlib import Path
from typing import Any

from ..rules.models import VerificationStatus
from .models import DataSource, HistoricalDataError, SourceCategory


class SourceRegistry:
    """In-memory registry that rejects conflicting reuse of a source ID."""

    def __init__(self, sources: tuple[DataSource, ...] = ()) -> None:
        self._sources: dict[str, DataSource] = {}
        for source in sources:
            self.register(source)

    @property
    def sources(self) -> tuple[DataSource, ...]:
        """Return the registered sources in insertion order."""
        return tuple(self._sources.values())

    def register(self, source: DataSource) -> None:
        """Add a source, rejecting an ID already used for different metadata."""
        source.validate()
        existing = self._sources.get(source.source_id)
        if existing is not None and existing != source:
            raise HistoricalDataError(
                f"Source ID {source.source_id!r} is already registered differently."
            )
        self._sources[source.source_id] = source

    def get(self, source_id: str) -> DataSource:
        """Return a registered source or raise a clear provenance error."""
        try:
            return self._sources[source_id]
        except KeyError as error:
            raise HistoricalDataError(
                f"Unknown historical data source: {source_id!r}."
            ) from error


def load_source_registry(path: str | Path) -> SourceRegistry:
    """Load and validate the versioned JSON source registry."""
    registry_path = Path(path)
    try:
        payload = json.loads(registry_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise HistoricalDataError(
            f"Invalid source registry JSON in {registry_path}: {error.msg}."
        ) from error

    if (
        not isinstance(payload, dict)
        or payload.get("schema_version") != 1
        or not isinstance(payload.get("sources"), list)
    ):
        raise HistoricalDataError(
            "Source registry must have schema_version 1 and a sources list."
        )

    sources: list[DataSource] = []
    for index, item in enumerate(payload["sources"], start=1):
        if not isinstance(item, dict):
            raise HistoricalDataError(f"Source registry entry {index} must be an object.")
        try:
            sources.append(_source_from_mapping(item))
        except (KeyError, TypeError, ValueError) as error:
            raise HistoricalDataError(
                f"Invalid source registry entry {index}: {error}"
            ) from error
    return SourceRegistry(tuple(sources))


def save_source_registry(registry: SourceRegistry, path: str | Path) -> None:
    """Write registry metadata as UTF-8 JSON."""
    registry_path = Path(path)
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    registry_path.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "sources": [_source_to_mapping(source) for source in registry.sources],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


def _source_from_mapping(value: dict[str, Any]) -> DataSource:
    return DataSource(
        source_id=value["source_id"],
        source_name=value["source_name"],
        source_category=SourceCategory(value["source_category"]),
        authority_level=value["authority_level"],
        title=value["title"],
        url=value["url"],
        retrieved_at=datetime.fromisoformat(value["retrieved_at"]),
        verification_status=VerificationStatus(value["verification_status"]),
        publication_date=_optional_date(value.get("publication_date")),
        effective_from=_optional_date(value.get("effective_from")),
        effective_to=_optional_date(value.get("effective_to")),
        verified_by=value.get("verified_by"),
        last_reviewed_at=_optional_datetime(value.get("last_reviewed_at")),
        notes=value.get("notes", ""),
    )


def _source_to_mapping(source: DataSource) -> dict[str, object]:
    return {
        "source_id": source.source_id,
        "source_name": source.source_name,
        "source_category": source.source_category.value,
        "authority_level": source.authority_level,
        "title": source.title,
        "url": source.url,
        "publication_date": _date_text(source.publication_date),
        "retrieved_at": source.retrieved_at.isoformat(),
        "effective_from": _date_text(source.effective_from),
        "effective_to": _date_text(source.effective_to),
        "verification_status": source.verification_status.value,
        "verified_by": source.verified_by,
        "last_reviewed_at": (
            source.last_reviewed_at.isoformat()
            if source.last_reviewed_at
            else None
        ),
        "notes": source.notes,
    }


def _date_text(value: date | None) -> str | None:
    return value.isoformat() if value else None


def _optional_date(value: str | None) -> date | None:
    return date.fromisoformat(value) if value else None


def _optional_datetime(value: str | None) -> datetime | None:
    return datetime.fromisoformat(value) if value else None
