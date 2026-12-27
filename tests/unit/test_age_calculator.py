from datetime import date

import pytest

from immigration_sim import ApplicantProfile, calculate_age_points


@pytest.mark.parametrize(
    ("age", "expected_points", "rule_id"),
    [
        (18, 25, "6D11"),
        (24, 25, "6D11"),
        (25, 30, "6D12"),
        (32, 30, "6D12"),
        (33, 25, "6D13"),
        (39, 25, "6D13"),
        (40, 15, "6D14"),
        (44, 15, "6D14"),
    ],
)
def test_verified_age_boundaries(
    age: int,
    expected_points: int,
    rule_id: str,
) -> None:
    result = calculate_age_points(
        ApplicantProfile(applicant_id="age-test", age=age),
        date(2026, 12, 27),
    )

    assert result.points == expected_points
    assert result.rule_id == rule_id
    assert result.status == "AWARDED"
    assert result.rules_version == "MGR1994-C296"


@pytest.mark.parametrize("age", [17, 45, 60])
def test_current_rules_return_zero_when_no_age_band_awards_points(age: int) -> None:
    result = calculate_age_points(
        ApplicantProfile(applicant_id="age-test", age=age),
        date(2026, 12, 27),
    )

    assert result.points == 0
    assert result.status == "NOT_AWARDED"


@pytest.mark.parametrize(
    ("age", "expected_points", "rule_id"),
    [
        (18, 35, "6D11"),
        (20, 35, "6D11"),
        (21, 40, "6D12"),
        (29, 40, "6D12"),
        (30, 32, "6D13"),
        (33, 32, "6D13"),
        (34, 24, "6D14"),
        (36, 24, "6D14"),
        (37, 16, "6D15"),
        (39, 16, "6D15"),
        (40, 8, "6D16"),
        (41, 8, "6D16"),
        (42, 4, "6D17"),
        (43, 4, "6D17"),
    ],
)
def test_reformed_age_boundaries_for_applications_from_july_2027(
    age: int,
    expected_points: int,
    rule_id: str,
) -> None:
    result = calculate_age_points(
        ApplicantProfile(applicant_id="age-test", age=age),
        date(2027, 7, 1),
    )

    assert result.points == expected_points
    assert result.rule_id == rule_id
    assert result.rules_version == "MGR1994-PTREFORM-2026"


@pytest.mark.parametrize("age", [17, 44, 60])
def test_reformed_rules_do_not_award_points_outside_listed_age_bands(age: int) -> None:
    result = calculate_age_points(
        ApplicantProfile(applicant_id="age-test", age=age),
        date(2027, 7, 1),
    )

    assert result.points == 0
    assert result.status == "NOT_AWARDED"


def test_missing_age_is_unknown() -> None:
    result = calculate_age_points(
        ApplicantProfile(applicant_id="age-test"),
        date(2026, 12, 27),
    )

    assert result.status == "UNKNOWN"
    assert result.points is None


def test_age_before_effective_compilation_is_not_applied() -> None:
    result = calculate_age_points(
        ApplicantProfile(applicant_id="age-test", age=30),
        date(2026, 12, 15),
    )

    assert result.status == "NOT_APPLICABLE"
    assert result.points is None


def test_rule_version_changes_on_application_date_cutoff() -> None:
    profile = ApplicantProfile(applicant_id="age-test", age=28)

    before_reform = calculate_age_points(profile, date(2027, 6, 30))
    on_reform = calculate_age_points(profile, date(2027, 7, 1))

    assert before_reform.points == 30
    assert before_reform.rules_version == "MGR1994-C296"
    assert on_reform.points == 40
    assert on_reform.rules_version == "MGR1994-PTREFORM-2026"
