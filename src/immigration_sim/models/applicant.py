"""Applicant profile models and validation."""

from dataclasses import asdict, dataclass
from enum import Enum
from typing import Any


class PartnerStatus(str, Enum):
    """Relationship states relevant to a future points assessment."""

    UNKNOWN = "unknown"
    SINGLE = "single"
    PARTNER_POINTS_ELIGIBLE = "partner_points_eligible"
    PARTNER_NOT_POINTS_ELIGIBLE = "partner_not_points_eligible"


class EducationLevel(str, Enum):
    """High-level qualification categories, without awarding points."""

    UNKNOWN = "unknown"
    NONE = "no_formal_qualification"
    SECONDARY = "secondary"
    DIPLOMA = "diploma_or_certificate"
    BACHELOR = "bachelor_degree"
    HONOURS_MASTERS = "honours_or_masters_degree"
    PHD = "doctorate"


class EnglishTestType(str, Enum):
    """Supported English test identifiers."""

    UNKNOWN = "unknown"
    IELTS = "ielts"
    PTE = "pte"
    TOEFL = "toefl"
    CAMBRIDGE = "cambridge"
    OET = "oet"


class EnglishProficiency(str, Enum):
    """Applicant-selected English proficiency levels for points testing."""

    UNKNOWN = "unknown"
    COMPETENT = "competent"
    PROFICIENT = "proficient"
    SUPERIOR = "superior"


class ApplicantValidationError(ValueError):
    """Raised when applicant profile information is structurally invalid."""


@dataclass(frozen=True)
class EnglishTestResult:
    """An applicant-entered English test result."""

    test_type: EnglishTestType = EnglishTestType.UNKNOWN
    proficiency: EnglishProficiency = EnglishProficiency.UNKNOWN
    overall_score: float | None = None
    listening_score: float | None = None
    reading_score: float | None = None
    writing_score: float | None = None
    speaking_score: float | None = None

    def validate(self) -> list[str]:
        """Return field names with structurally invalid scores."""
        errors: list[str] = []
        if self.overall_score is not None and self.overall_score < 0:
            errors.append("english_test.overall_score")
        for name, score in (
            ("listening_score", self.listening_score),
            ("reading_score", self.reading_score),
            ("writing_score", self.writing_score),
            ("speaking_score", self.speaking_score),
        ):
            if score is not None and score < 0:
                errors.append(f"english_test.{name}")
        return errors


@dataclass(frozen=True)
class EmploymentHistory:
    """Employment duration inputs kept separate from points rules."""

    overseas_years: float | None = None
    australian_years: float | None = None

    def validate(self) -> list[str]:
        """Return invalid employment duration field names."""
        errors: list[str] = []
        if self.overseas_years is not None and self.overseas_years < 0:
            errors.append("employment.overseas_years")
        if self.australian_years is not None and self.australian_years < 0:
            errors.append("employment.australian_years")
        return errors


@dataclass(frozen=True)
class PartnerProfile:
    """Optional partner information relevant to later rules evaluation."""

    status: PartnerStatus = PartnerStatus.UNKNOWN
    competent_english: bool | None = None
    skilled: bool | None = None


@dataclass(frozen=True)
class Qualification:
    """Education information kept separate from any migration point award."""

    level: EducationLevel = EducationLevel.UNKNOWN
    australian: bool | None = None
    specialist_education: bool | None = None
    regional_study: bool | None = None


@dataclass(frozen=True)
class ApplicantProfile:
    """Input data for a future skilled migration points assessment."""

    applicant_id: str
    age: int | None = None
    partner_status: PartnerStatus = PartnerStatus.UNKNOWN
    partner: PartnerProfile = PartnerProfile()
    education_level: EducationLevel = EducationLevel.UNKNOWN
    qualification: Qualification = Qualification()
    english_test: EnglishTestResult = EnglishTestResult()
    employment: EmploymentHistory = EmploymentHistory()
    occupation_code: str | None = None
    visa_subclasses: tuple[str, ...] = ()

    @property
    def missing_fields(self) -> tuple[str, ...]:
        """Return fields that have not been supplied by the applicant."""
        missing: list[str] = []
        if self.age is None:
            missing.append("age")
        if self.partner_status is PartnerStatus.UNKNOWN:
            missing.append("partner_status")
        if self.education_level is EducationLevel.UNKNOWN:
            missing.append("education_level")
        if self.english_test.test_type is EnglishTestType.UNKNOWN:
            missing.append("english_test.test_type")
        if self.english_test.proficiency is EnglishProficiency.UNKNOWN:
            missing.append("english_test.proficiency")
        if self.english_test.overall_score is None:
            missing.append("english_test.overall_score")
        if self.employment.overseas_years is None:
            missing.append("employment.overseas_years")
        if self.employment.australian_years is None:
            missing.append("employment.australian_years")
        if not self.occupation_code:
            missing.append("occupation_code")
        return tuple(missing)

    def validate(self) -> None:
        """Validate structural profile fields and raise actionable errors."""
        errors = list(self.english_test.validate())
        errors.extend(self.employment.validate())

        if not self.applicant_id.strip():
            errors.append("applicant_id")
        if self.age is not None and not 18 <= self.age <= 120:
            errors.append("age")
        if self.occupation_code is not None:
            occupation_code = self.occupation_code.strip()
            if occupation_code and not occupation_code.isdigit():
                errors.append("occupation_code")
            elif occupation_code and len(occupation_code) != 6:
                errors.append("occupation_code")

        if errors:
            raise ApplicantValidationError(
                "Invalid applicant profile: " + ", ".join(sorted(set(errors)))
            )

    def to_dict(self) -> dict[str, Any]:
        """Serialize the profile into a UI-independent dictionary."""
        data = asdict(self)
        data["partner_status"] = self.partner_status.value
        data["partner"]["status"] = self.partner.status.value
        data["education_level"] = self.education_level.value
        data["qualification"]["level"] = self.qualification.level.value
        data["english_test"]["test_type"] = self.english_test.test_type.value
        data["english_test"]["proficiency"] = self.english_test.proficiency.value
        data["visa_subclasses"] = list(self.visa_subclasses)
        return data
