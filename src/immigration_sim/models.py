"""Structured applicant profile models."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import date, datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4


class MaritalStatus(str, Enum):
    UNKNOWN = "unknown"
    SINGLE = "single"
    MARRIED = "married"
    DE_FACTO = "de_facto"
    DIVORCED = "divorced"
    WIDOWED = "widowed"


class EmploymentType(str, Enum):
    UNKNOWN = "unknown"
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    CASUAL = "casual"
    CONTRACT = "contract"


class VerificationStatus(str, Enum):
    UNKNOWN = "unknown"
    UNVERIFIED = "unverified"
    VERIFIED = "verified"


@dataclass
class PartnerProfile:
    relationship_status: MaritalStatus = MaritalStatus.UNKNOWN
    partner_age: int | None = None
    partner_english_status: str | None = None
    partner_skills_assessment: bool | None = None
    partner_occupation: str | None = None
    partner_assessment_authority: str | None = None

    def __post_init__(self) -> None:
        if self.partner_age is not None and not 18 <= self.partner_age <= 120:
            raise ValueError("Partner age must be between 18 and 120.")


@dataclass
class EnglishTest:
    provider: str
    test_name: str
    test_date: date
    listening_score: float | None = None
    reading_score: float | None = None
    writing_score: float | None = None
    speaking_score: float | None = None
    overall_score: float | None = None

    def __post_init__(self) -> None:
        if not self.provider.strip() or not self.test_name.strip():
            raise ValueError("English test provider and test name are required.")
        if self.test_date > date.today():
            raise ValueError("English test date cannot be in the future.")
        for name in (
            "listening_score",
            "reading_score",
            "writing_score",
            "speaking_score",
            "overall_score",
        ):
            score = getattr(self, name)
            if score is not None and not 0 <= score <= 990:
                raise ValueError(f"{name} must be between 0 and 990.")


@dataclass
class Qualification:
    qualification_level: str
    qualification_title: str
    institution: str | None = None
    country: str | None = None
    completion_date: date | None = None
    australian_qualification: bool | None = None
    specialist_education: bool | None = None
    regional_study: bool | None = None

    def __post_init__(self) -> None:
        if not self.qualification_level.strip():
            raise ValueError("Qualification level is required.")
        if not self.qualification_title.strip():
            raise ValueError("Qualification title is required.")
        if self.completion_date and self.completion_date > date.today():
            raise ValueError("Qualification completion date cannot be in the future.")


@dataclass
class EmploymentRecord:
    job_title: str
    employer_name: str | None = None
    occupation_code: str | None = None
    country: str | None = None
    employment_type: EmploymentType = EmploymentType.UNKNOWN
    start_date: date | None = None
    end_date: date | None = None
    hours_per_week: float | None = None
    claimed_skilled_experience: bool | None = None
    verification_status: VerificationStatus = VerificationStatus.UNKNOWN

    def __post_init__(self) -> None:
        if not self.job_title.strip():
            raise ValueError("Employment job title is required.")
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValueError("Employment start date cannot be after end date.")
        if self.end_date and self.end_date > date.today():
            raise ValueError("Employment end date cannot be in the future.")
        if self.hours_per_week is not None and not 0 < self.hours_per_week <= 168:
            raise ValueError("Hours per week must be greater than 0 and at most 168.")


@dataclass
class Applicant:
    applicant_id: str = field(default_factory=lambda: str(uuid4()))
    date_of_birth: date | None = None
    country_of_passport: str | None = None
    marital_status: MaritalStatus = MaritalStatus.UNKNOWN
    current_country: str | None = None
    current_state: str | None = None
    current_postcode: str | None = None
    partner: PartnerProfile | None = None
    english_tests: list[EnglishTest] = field(default_factory=list)
    qualifications: list[Qualification] = field(default_factory=list)
    employment_records: list[EmploymentRecord] = field(default_factory=list)
    target_subclasses: list[str] = field(default_factory=lambda: ["189", "190", "491"])
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self) -> None:
        if not self.applicant_id.strip():
            raise ValueError("Applicant ID is required.")
        if self.date_of_birth and self.date_of_birth > date.today():
            raise ValueError("Date of birth cannot be in the future.")
        if self.date_of_birth:
            age = (date.today() - self.date_of_birth).days / 365.25
            if age > 120:
                raise ValueError("Date of birth indicates an age greater than 120.")
        supported = {"189", "190", "491"}
        invalid = set(self.target_subclasses) - supported
        if invalid:
            raise ValueError(f"Unsupported visa subclasses: {sorted(invalid)}")

    def touch(self) -> None:
        self.updated_at = datetime.now(timezone.utc)

    def missing_information(self) -> list[str]:
        missing: list[str] = []
        if self.date_of_birth is None:
            missing.append("date_of_birth")
        if self.marital_status == MaritalStatus.UNKNOWN:
            missing.append("marital_status")
        if not self.english_tests:
            missing.append("english_test")
        if not self.qualifications:
            missing.append("qualification")
        if not self.employment_records:
            missing.append("employment_history")
        return missing

    def duplicate(self) -> "Applicant":
        data = self.to_dict()
        data["applicant_id"] = str(uuid4())
        data["created_at"] = datetime.now(timezone.utc).isoformat()
        data["updated_at"] = data["created_at"]
        return Applicant.from_dict(data)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["marital_status"] = self.marital_status.value
        if data.get("partner") and self.partner:
            data["partner"]["relationship_status"] = (
                self.partner.relationship_status.value
            )
        for test in data["english_tests"]:
            test["test_date"] = test["test_date"].isoformat()
        for qualification in data["qualifications"]:
            if qualification["completion_date"]:
                qualification["completion_date"] = qualification["completion_date"].isoformat()
        for employment in data["employment_records"]:
            employment["employment_type"] = employment["employment_type"].value
            employment["verification_status"] = employment["verification_status"].value
            if employment["start_date"]:
                employment["start_date"] = employment["start_date"].isoformat()
            if employment["end_date"]:
                employment["end_date"] = employment["end_date"].isoformat()
        data["date_of_birth"] = self.date_of_birth.isoformat() if self.date_of_birth else None
        data["created_at"] = self.created_at.isoformat()
        data["updated_at"] = self.updated_at.isoformat()
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Applicant":
        data = dict(data)
        if data.get("date_of_birth"):
            data["date_of_birth"] = date.fromisoformat(data["date_of_birth"])
        data["marital_status"] = MaritalStatus(data.get("marital_status", "unknown"))
        data["created_at"] = datetime.fromisoformat(
            data.get("created_at", datetime.now(timezone.utc).isoformat())
        )
        data["updated_at"] = datetime.fromisoformat(
            data.get("updated_at", datetime.now(timezone.utc).isoformat())
        )

        partner = data.get("partner")
        if partner:
            partner = dict(partner)
            partner["relationship_status"] = MaritalStatus(
                partner.get("relationship_status", "unknown")
            )
            data["partner"] = PartnerProfile(**partner)
        else:
            data["partner"] = None

        data["english_tests"] = [
            EnglishTest(**{**test, "test_date": date.fromisoformat(test["test_date"])})
            for test in data.get("english_tests", [])
        ]
        data["qualifications"] = [
            Qualification(
                **{
                    **qualification,
                    "completion_date": (
                        date.fromisoformat(qualification["completion_date"])
                        if qualification.get("completion_date")
                        else None
                    ),
                }
            )
            for qualification in data.get("qualifications", [])
        ]
        data["employment_records"] = [
            EmploymentRecord(
                **{
                    **employment,
                    "employment_type": EmploymentType(
                        employment.get("employment_type", "unknown")
                    ),
                    "verification_status": VerificationStatus(
                        employment.get("verification_status", "unknown")
                    ),
                    "start_date": (
                        date.fromisoformat(employment["start_date"])
                        if employment.get("start_date")
                        else None
                    ),
                    "end_date": (
                        date.fromisoformat(employment["end_date"])
                        if employment.get("end_date")
                        else None
                    ),
                }
            )
            for employment in data.get("employment_records", [])
        ]
        return cls(**data)
