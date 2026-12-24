from datetime import date, timedelta

import pytest

from immigration_sim.models import (
    Applicant,
    EmploymentRecord,
    EnglishTest,
    MaritalStatus,
    Qualification,
)
from immigration_sim.profiles import load_profile, save_profile


def test_applicant_round_trip_and_missing_information() -> None:
    applicant = Applicant(date_of_birth=date(1995, 1, 2))

    restored = Applicant.from_dict(applicant.to_dict())

    assert restored.applicant_id == applicant.applicant_id
    assert restored.date_of_birth == date(1995, 1, 2)
    assert restored.missing_information() == [
        "marital_status",
        "english_test",
        "qualification",
        "employment_history",
    ]


def test_invalid_date_and_subclass_are_rejected() -> None:
    with pytest.raises(ValueError, match="future"):
        Applicant(date_of_birth=date.today() + timedelta(days=1))

    with pytest.raises(ValueError, match="Unsupported"):
        Applicant(target_subclasses=["188"])


def test_profile_json_save_load(tmp_path) -> None:
    applicant = Applicant(
        marital_status=MaritalStatus.SINGLE,
        date_of_birth=date(1995, 1, 2),
        english_tests=[
            EnglishTest(
                provider="Example",
                test_name="Example English Test",
                test_date=date.today() - timedelta(days=30),
                listening_score=8,
                reading_score=8,
                writing_score=7,
                speaking_score=8,
            )
        ],
        qualifications=[
            Qualification(
                qualification_level="Bachelor degree",
                qualification_title="Example qualification",
            )
        ],
        employment_records=[
            EmploymentRecord(job_title="Example occupation", hours_per_week=38)
        ],
    )

    save_profile(applicant, tmp_path)
    restored = load_profile(applicant.applicant_id, tmp_path)

    assert restored.marital_status == MaritalStatus.SINGLE
    assert restored.english_tests[0].provider == "Example"
    assert restored.qualifications[0].qualification_title == "Example qualification"
    assert restored.employment_records[0].hours_per_week == 38
    assert restored.missing_information() == []


def test_duplicate_profile_creates_new_id() -> None:
    applicant = Applicant(date_of_birth=date(1995, 1, 2))

    duplicate = applicant.duplicate()

    assert duplicate.applicant_id != applicant.applicant_id
    assert duplicate.date_of_birth == applicant.date_of_birth


def test_invalid_employment_dates_are_rejected() -> None:
    with pytest.raises(ValueError, match="start date cannot be after"):
        EmploymentRecord(
            job_title="Example occupation",
            start_date=date(2025, 2, 1),
            end_date=date(2025, 1, 1),
        )
