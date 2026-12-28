<<<<<<< HEAD
"""Core package for the Australian Immigration Simulator."""

from importlib.metadata import PackageNotFoundError, version

from .models.applicant import (
    ApplicantProfile,
    ApplicantValidationError,
    EducationLevel,
    EnglishTestResult,
    EnglishProficiency,
    EnglishTestType,
    EmploymentHistory,
    PartnerStatus,
    PartnerProfile,
    Qualification,
)
from .calculator import (
    AgePointsResult,
    EnglishPointsResult,
    PointsAssessment,
    CategoryPoints,
    calculate_age_points,
    calculate_english_points,
    calculate_points_assessment,
)
from .rules import (
    RuleCategory,
    RuleRecord,
    RuleRepository,
    RulesValidationError,
    VerificationStatus,
    verified_schedule6d_rules,
)
from .interaction.profile_chat import get_chat_help_response, parse_chat_answer

__all__ = [
    "ApplicantProfile",
    "ApplicantValidationError",
    "EducationLevel",
    "EnglishTestResult",
    "EnglishProficiency",
    "EnglishTestType",
    "EmploymentHistory",
    "PartnerStatus",
    "PartnerProfile",
    "Qualification",
    "AgePointsResult",
    "calculate_age_points",
    "EnglishPointsResult",
    "calculate_english_points",
    "CategoryPoints",
    "PointsAssessment",
    "calculate_points_assessment",
    "RuleCategory",
    "RuleRecord",
    "RuleRepository",
    "RulesValidationError",
    "VerificationStatus",
    "verified_schedule6d_rules",
    "get_application_status",
    "parse_chat_answer",
    "get_chat_help_response",
]


def get_application_status() -> dict[str, str]:
    """Return basic package status without starting the dashboard."""
    try:
        package_version = version("australian-immigration-simulator")
    except PackageNotFoundError:
        package_version = "development"

    return {
        "name": "Australian Immigration Simulator",
        "status": "Initial Development",
        "package_version": package_version,
    }
=======
"""Core package for the Australian immigration simulator."""

from .health import health_status

__all__ = ["health_status"]

>>>>>>> 3a282b0 (xz)
