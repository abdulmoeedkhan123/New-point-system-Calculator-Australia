"""Analytics over source-traceable historical invitation records."""

import csv
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from statistics import mean, median


@dataclass(frozen=True)
class InvitationInsightRecord:
    """One normalized dashboard analytics row."""

    round_date: date
    visa_subclass: str
    occupation_code: str | None
    occupation_name: str | None
    minimum_points: int | None
    invitation_count: int | None
    tie_breaking_information: str | None
    source_id: str
    source_sha256: str
    verification_status: str


@dataclass(frozen=True)
class InvitationSummary:
    """Headline metrics for a filtered historical dataset."""

    total_invitations: int
    round_count: int
    occupation_count: int
    minimum_occupation_score: int | None
    median_occupation_score: int | None
    maximum_occupation_score: int | None


def load_invitation_insights(path: str | Path) -> tuple[InvitationInsightRecord, ...]:
    """Load a processed invitation snapshot without modifying provenance fields."""
    records: list[InvitationInsightRecord] = []
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {
            "round_date",
            "visa_subclass",
            "occupation_code",
            "occupation_name",
            "minimum_points",
            "invitation_count",
            "tie_breaking_information",
            "source_id",
            "source_sha256",
            "verification_status",
        }
        if reader.fieldnames is None or not required.issubset(reader.fieldnames):
            missing = sorted(required - set(reader.fieldnames or ()))
            raise ValueError(
                "Processed invitation data is missing columns: " + ", ".join(missing)
            )
        for row in reader:
            records.append(
                InvitationInsightRecord(
                    round_date=date.fromisoformat(row["round_date"]),
                    visa_subclass=row["visa_subclass"],
                    occupation_code=row["occupation_code"] or None,
                    occupation_name=row["occupation_name"] or None,
                    minimum_points=_optional_int(row["minimum_points"]),
                    invitation_count=_optional_int(row["invitation_count"]),
                    tie_breaking_information=row["tie_breaking_information"] or None,
                    source_id=row["source_id"],
                    source_sha256=row["source_sha256"],
                    verification_status=row["verification_status"],
                )
            )
    return tuple(records)


def filter_invitation_insights(
    records: tuple[InvitationInsightRecord, ...],
    *,
    years: tuple[int, ...] | None = None,
    subclasses: tuple[str, ...] | None = None,
    occupation_query: str = "",
) -> tuple[InvitationInsightRecord, ...]:
    """Filter records by dashboard dimensions without changing source rows."""
    query = occupation_query.strip().lower()
    return tuple(
        record
        for record in records
        if (years is None or record.round_date.year in years)
        and (subclasses is None or record.visa_subclass in subclasses)
        and (
            not query
            or query in (record.occupation_code or "").lower()
            or query in (record.occupation_name or "").lower()
        )
    )


def summarize_invitations(
    records: tuple[InvitationInsightRecord, ...],
) -> InvitationSummary:
    """Calculate headline counts and occupation-score statistics."""
    round_records = [
        record
        for record in records
        if record.occupation_code is None and record.invitation_count is not None
    ]
    score_records = [
        record
        for record in records
        if record.occupation_code is not None and record.minimum_points is not None
    ]
    scores = [record.minimum_points for record in score_records]
    return InvitationSummary(
        total_invitations=sum(record.invitation_count or 0 for record in round_records),
        round_count=len(
            {
                (record.round_date, record.visa_subclass)
                for record in round_records
            }
        ),
        occupation_count=len(
            {
                record.occupation_code
                for record in score_records
            }
        ),
        minimum_occupation_score=min(scores) if scores else None,
        median_occupation_score=round(median(scores), 1) if scores else None,
        maximum_occupation_score=max(scores) if scores else None,
    )


def invitation_trend(
    records: tuple[InvitationInsightRecord, ...],
) -> tuple[dict[str, int | str], ...]:
    """Aggregate published round invitations by date and subclass."""
    totals: dict[tuple[date, str], int] = {}
    for record in records:
        if record.occupation_code is None and record.invitation_count is not None:
            key = (record.round_date, record.visa_subclass)
            totals[key] = totals.get(key, 0) + record.invitation_count
    return tuple(
        {
            "Round date": round_date.isoformat(),
            "Subclass": subclass,
            "Invitations": count,
        }
        for (round_date, subclass), count in sorted(totals.items())
    )


def annual_invitation_trend(
    records: tuple[InvitationInsightRecord, ...],
) -> tuple[dict[str, int], ...]:
    """Aggregate invitation counts by year and subclass."""
    totals: dict[tuple[int, str], int] = {}
    for record in records:
        if record.occupation_code is None and record.invitation_count is not None:
            key = (record.round_date.year, record.visa_subclass)
            totals[key] = totals.get(key, 0) + record.invitation_count
    return tuple(
        {"Year": year, "Subclass": subclass, "Invitations": count}
        for (year, subclass), count in sorted(totals.items())
    )


def occupation_score_insights(
    records: tuple[InvitationInsightRecord, ...],
) -> tuple[dict[str, int | float | str], ...]:
    """Aggregate published minimum scores by ANZSCO code and subclass."""
    grouped: dict[tuple[str, str, str], list[int]] = {}
    for record in records:
        if (
            record.occupation_code is not None
            and record.occupation_name is not None
            and record.minimum_points is not None
        ):
            key = (
                record.occupation_code,
                record.occupation_name,
                record.visa_subclass,
            )
            grouped.setdefault(key, []).append(record.minimum_points)
    return tuple(
        {
            "ANZSCO": code,
            "Occupation": name,
            "Subclass": subclass,
            "Average published minimum": round(mean(scores), 1),
            "Lowest published minimum": min(scores),
            "Highest published minimum": max(scores),
            "Published observations": len(scores),
        }
        for (code, name, subclass), scores in sorted(grouped.items())
    )


def _optional_int(value: str) -> int | None:
    return int(value) if value else None
