"""Models for source metadata and published historical invitation records."""

from dataclasses import dataclass
from datetime import date, datetime
from enum import Enum
from urllib.parse import urlparse

from ..rules.models import VerificationStatus


class HistoricalDataError(ValueError):
    """Raised when historical data or its provenance is invalid."""


class SourceCategory(str, Enum):
    """Authority class for a source used in a historical dataset."""

    OFFICIAL_GOVERNMENT = "official_government"
    SECONDARY = "secondary"


@dataclass(frozen=True)
class DataSource:
    """Registry entry describing the origin and review state of a source."""

    source_id: str
    source_name: str
    source_category: SourceCategory
    authority_level: int
    title: str
    url: str
    retrieved_at: datetime
    verification_status: VerificationStatus
    publication_date: date | None = None
    effective_from: date | None = None
    effective_to: date | None = None
    verified_by: str | None = None
    last_reviewed_at: datetime | None = None
    notes: str = ""

    def __post_init__(self) -> None:
        self.validate()

    def validate(self) -> None:
        """Validate required source metadata before it enters the registry."""
        required = {
            "source_id": self.source_id,
            "source_name": self.source_name,
            "title": self.title,
            "url": self.url,
        }
        missing = [name for name, value in required.items() if not value.strip()]
        if missing:
            raise HistoricalDataError(
                "Missing source fields: " + ", ".join(sorted(missing))
            )
        parsed_url = urlparse(self.url)
        if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
            raise HistoricalDataError("Source URL must be an absolute HTTP(S) URL.")
        if not 1 <= self.authority_level <= 5:
            raise HistoricalDataError("Authority level must be between 1 and 5.")
        if self.effective_from and self.effective_to and self.effective_to < self.effective_from:
            raise HistoricalDataError("Source effective_to cannot precede effective_from.")
        if not _is_timezone_aware(self.retrieved_at):
            raise HistoricalDataError("retrieved_at must include a timezone.")
        if self.last_reviewed_at and not _is_timezone_aware(self.last_reviewed_at):
            raise HistoricalDataError("last_reviewed_at must include a timezone.")
        if (
            self.verification_status is VerificationStatus.VERIFIED
            and self.last_reviewed_at is None
        ):
            raise HistoricalDataError(
                "Verified sources require a last_reviewed_at timestamp."
            )


@dataclass(frozen=True)
class HistoricalInvitationRecord:
    """One normalized, source-traceable historical invitation observation."""

    record_id: str
    round_date: date
    visa_subclass: str
    occupation_code: str | None
    occupation_name: str | None
    minimum_points: int | None
    invitation_count: int | None
    tie_breaking_information: str | None
    source_id: str
    source_row: int
    source_sha256: str
    verification_status: VerificationStatus


@dataclass(frozen=True)
class DataConflict:
    """Conflicting values for what appears to be the same published record."""

    record_key: tuple[date, str, str | None, int | None]
    record_ids: tuple[str, ...]
    conflicting_fields: tuple[str, ...]


@dataclass(frozen=True)
class IngestionReport:
    """Validation and provenance summary for one imported source snapshot."""

    raw_path: str
    source: DataSource
    source_sha256: str
    processed_at: datetime
    records: tuple[HistoricalInvitationRecord, ...]
    missing_value_counts: tuple[tuple[str, int], ...]
    unmapped_columns: tuple[str, ...]
    ignored_columns: tuple[str, ...]
    duplicate_groups: tuple[tuple[str, ...], ...]
    conflicts: tuple[DataConflict, ...]

    @property
    def is_publishable(self) -> bool:
        """Whether the normalized snapshot passed duplicate/conflict review."""
        return (
            bool(self.records)
            and not self.unmapped_columns
            and not self.duplicate_groups
            and not self.conflicts
        )


def _is_timezone_aware(value: datetime) -> bool:
    return value.tzinfo is not None and value.utcoffset() is not None
