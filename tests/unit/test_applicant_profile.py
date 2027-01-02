import pytest
from datetime import date

from immigration_sim import (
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


def test_valid_applicant_profile_passes_validation() -> None:
    profile = ApplicantProfile(
        applicant_id="example-1",
        age=32,
        partner_status=PartnerStatus.SINGLE,
        partner=PartnerProfile(status=PartnerStatus.SINGLE),
        education_level=EducationLevel.BACHELOR,
        qualification=Qualification(
            level=EducationLevel.BACHELOR,
            australian=False,
            specialist_education=False,
            regional_study=False,
        ),
        english_test=EnglishTestResult(
            test_type=EnglishTestType.IELTS,
            proficiency=EnglishProficiency.SUPERIOR,
            overall_score=7.5,
            test_date=date(2026, 1, 1),
            listening_score=8.0,
            reading_score=8.0,
            writing_score=8.0,
            speaking_score=8.0,
            at_test_center=True,
        ),
        employment=EmploymentHistory(overseas_years=4, australian_years=2),
        occupation_code="261313",
        visa_subclasses=("189", "190", "491"),
    )

    profile.validate()

    assert profile.missing_fields == ()
    assert profile.to_dict()["english_test"]["test_type"] == "ielts"


def test_missing_profile_fields_are_identified_not_treated_as_negative() -> None:
    profile = ApplicantProfile(applicant_id="example-2")

    assert set(profile.missing_fields) == {
        "age",
        "partner_status",
        "education_level",
        "english_test.test_type",
        "english_test.test_date",
        "english_test.listening_score",
        "english_test.reading_score",
        "english_test.writing_score",
        "english_test.speaking_score",
        "english_test.at_test_center",
        "employment.overseas_years",
        "employment.australian_years",
        "occupation_code",
    }


def test_partial_profile_can_be_saved_with_unknown_information() -> None:
    profile = ApplicantProfile(applicant_id="partial-profile")

    profile.validate()

    assert "age" in profile.missing_fields
    assert "english_test.test_type" in profile.missing_fields


@pytest.mark.parametrize("age", [-1, 121])
def test_invalid_age_is_rejected(age: int) -> None:
    profile = ApplicantProfile(applicant_id="example-3", age=age)

    with pytest.raises(ApplicantValidationError, match="age"):
        profile.validate()


def test_negative_employment_years_are_rejected() -> None:
    profile = ApplicantProfile(
        applicant_id="example-4",
        employment=EmploymentHistory(overseas_years=-1),
    )

    with pytest.raises(ApplicantValidationError, match="employment.overseas_years"):
        profile.validate()


@pytest.mark.parametrize("field", ["overseas_years", "australian_years"])
def test_non_finite_employment_years_are_rejected(field: str) -> None:
    employment = EmploymentHistory(
        overseas_years=float("nan"),
        australian_years=float("inf"),
    )
    profile = ApplicantProfile(
        applicant_id="example-non-finite",
        employment=employment,
    )

    with pytest.raises(ApplicantValidationError, match="employment\\."):
        profile.validate()


def test_invalid_occupation_code_is_rejected() -> None:
    profile = ApplicantProfile(
        applicant_id="example-5",
        occupation_code="engineer",
    )

    with pytest.raises(ApplicantValidationError, match="occupation_code"):
        profile.validate()


def test_component_english_score_is_validated_and_serialized() -> None:
    profile = ApplicantProfile(
        applicant_id="example-6",
        english_test=EnglishTestResult(
            test_type=EnglishTestType.IELTS,
            overall_score=7.0,
            listening_score=-1.0,
            reading_score=8.0,
            writing_score=7.0,
            speaking_score=7.5,
        ),
        partner=PartnerProfile(
            status=PartnerStatus.PARTNER_POINTS_ELIGIBLE,
            competent_english=True,
            skilled=False,
        ),
        qualification=Qualification(
            level=EducationLevel.BACHELOR,
            australian=True,
            specialist_education=False,
            regional_study=True,
        ),
    )

    with pytest.raises(ApplicantValidationError, match="english_test.listening_score"):
        profile.validate()

    valid_profile = ApplicantProfile(
        applicant_id="example-7",
        partner=PartnerProfile(status=PartnerStatus.PARTNER_POINTS_ELIGIBLE),
        qualification=Qualification(level=EducationLevel.BACHELOR),
    )

    serialized = valid_profile.to_dict()
    assert serialized["partner"]["status"] == "partner_points_eligible"
    assert serialized["qualification"]["level"] == "bachelor_degree"
