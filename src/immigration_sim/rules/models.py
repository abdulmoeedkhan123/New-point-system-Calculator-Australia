"""Data structures for migration rules."""

from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Any


class RuleCategory(str, Enum):
    """Supported migration rule categories."""

    AGE = "age"
    ENGLISH = "english"
    OVERSEAS_EMPLOYMENT = "overseas_employment"
    AUSTRALIAN_EMPLOYMENT = "australian_employment"
    EDUCATION = "education"
    AUSTRALIAN_STUDY = "australian_study"
    SPECIALIST_EDUCATION = "specialist_education"
    PROFESSIONAL_YEAR = "professional_year"
    COMMUNITY_LANGUAGE = "community_language"
    REGIONAL_STUDY = "regional_study"
    PARTNER = "partner"
    NOMINATION = "nomination"


class VerificationStatus(str, Enum):
    """Verification state for rules and source-backed data."""

    PENDING = "pending"
    VERIFIED = "verified"
    UNVERIFIED = "unverified"
    SUPERSEDED = "superseded"
    EXPIRED = "expired"
    REJECTED = "rejected"


class RulesValidationError(ValueError):
    """Raised for invalid or conflicting migration rule definitions."""


@dataclass(frozen=True)
class RuleRecord:
    """A date-aware migration rule record."""

    rule_id: str
    rule_name: str
    category: RuleCategory
    description: str
    points_value: int | None
    condition_definition: dict[str, Any]
    effective_from: date
    effective_to: date | None
    source_url: str
    verification_status: VerificationStatus
    last_reviewed: date | None
    rules_version: str

    def validate(self) -> None:
        """Validate required rule metadata and structural values."""
        errors: list[str] = []
        if not self.rule_id.strip():
            errors.append("rule_id")
        if not self.rule_name.strip():
            errors.append("rule_name")
        if not self.description.strip():
            errors.append("description")
        if not self.source_url.strip():
            errors.append("source_url")
        if not self.rules_version.strip():
            errors.append("rules_version")
        if self.effective_to is not None and self.effective_to < self.effective_from:
            errors.append("effective_to")
        if self.points_value is not None and self.points_value < 0:
            errors.append("points_value")
        if self.verification_status is VerificationStatus.VERIFIED:
            if self.last_reviewed is None:
                errors.append("last_reviewed")

        if errors:
            raise RulesValidationError(
                "Invalid migration rule: " + ", ".join(sorted(set(errors)))
            )

    def applies_on(self, assessment_date: date) -> bool:
        """Return whether this rule is effective on the assessment date."""
        return (
            self.effective_from <= assessment_date
            and (
                self.effective_to is None
                or assessment_date <= self.effective_to
            )
        )
