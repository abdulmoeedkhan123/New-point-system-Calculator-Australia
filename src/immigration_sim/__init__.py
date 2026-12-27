"""Core package for the Australian Immigration Simulator."""

from importlib.metadata import PackageNotFoundError, version

from .models.applicant import (
    ApplicantProfile,
    ApplicantValidationError,
    EducationLevel,
    EnglishTestResult,
    EnglishTestType,
    EmploymentHistory,
    PartnerStatus,
    PartnerProfile,
    Qualification,
)

__all__ = [
    "ApplicantProfile",
    "ApplicantValidationError",
    "EducationLevel",
    "EnglishTestResult",
    "EnglishTestType",
    "EmploymentHistory",
    "PartnerStatus",
    "PartnerProfile",
    "Qualification",
    "get_application_status",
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
