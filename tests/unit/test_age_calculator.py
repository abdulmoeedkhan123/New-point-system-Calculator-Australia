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
        (45, 0, "6D15"),
        (60, 0, "6D15"),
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
    assert result.points == 0
