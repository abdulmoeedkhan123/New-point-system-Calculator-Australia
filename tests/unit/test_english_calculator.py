from datetime import date

import pytest

from immigration_sim import (
    ApplicantProfile,
    EnglishProficiency,
    EnglishTestResult,
    EnglishTestType,
    calculate_english_points,
)


def profile(proficiency: EnglishProficiency) -> ApplicantProfile:
    return ApplicantProfile(
        applicant_id="english-test",
        english_test=EnglishTestResult(
            test_type=EnglishTestType.IELTS,
            proficiency=proficiency,
            overall_score=7.0,
        ),
    )


@pytest.mark.parametrize(
    ("proficiency", "expected_points", "rule_id"),
    [
        (EnglishProficiency.SUPERIOR, 20, "6D21"),
        (EnglishProficiency.PROFICIENT, 10, "6D22"),
        (EnglishProficiency.COMPETENT, 0, None),
    ],
)
def test_verified_english_points(
    proficiency: EnglishProficiency,
    expected_points: int,
    rule_id: str | None,
) -> None:
    result = calculate_english_points(profile(proficiency), date(2026, 12, 27))

    assert result.points == expected_points
    assert result.rule_id == rule_id
    assert result.rules_version == "MGR1994-C296"


def test_missing_english_proficiency_is_unknown() -> None:
    result = calculate_english_points(profile(EnglishProficiency.UNKNOWN), date(2026, 12, 27))

    assert result.status == "UNKNOWN"
    assert result.points is None


def test_english_before_effective_compilation_is_not_applied() -> None:
    result = calculate_english_points(
        profile(EnglishProficiency.SUPERIOR),
        date(2026, 12, 15),
    )

    assert result.status == "NOT_APPLICABLE"
    assert result.points is None


def test_reformed_english_points_use_reformed_rules_version() -> None:
    result = calculate_english_points(
        profile(EnglishProficiency.SUPERIOR),
        date(2027, 7, 1),
    )

    assert result.points == 20
    assert result.rule_id == "6D21"
    assert result.rules_version == "MGR1994-PTREFORM-2026"
