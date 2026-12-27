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
    score = {
        EnglishProficiency.SUPERIOR: 8.0,
        EnglishProficiency.PROFICIENT: 7.0,
        EnglishProficiency.COMPETENT: 6.0,
        EnglishProficiency.UNKNOWN: 5.0,
    }[proficiency]
    return ApplicantProfile(
        applicant_id="english-test",
        english_test=EnglishTestResult(
            test_type=EnglishTestType.IELTS,
            test_date=date(2026, 1, 1),
            listening_score=score,
            reading_score=score,
            writing_score=score,
            speaking_score=score,
            at_test_center=True,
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


def test_below_competent_component_scores_receive_no_points() -> None:
    result = calculate_english_points(profile(EnglishProficiency.UNKNOWN), date(2026, 12, 27))

    assert result.status == "NOT_AWARDED"
    assert result.points == 0
    assert result.proficiency is EnglishProficiency.UNKNOWN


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

    assert result.points == 40
    assert result.rule_id == "6D21"
    assert result.rules_version == "MGR1994-PTREFORM-2026"


def test_english_threshold_requires_each_component_to_meet_the_level() -> None:
    result = calculate_english_points(
        ApplicantProfile(
            applicant_id="mixed-english",
            english_test=EnglishTestResult(
                test_type=EnglishTestType.IELTS,
                test_date=date(2026, 1, 1),
                listening_score=8,
                reading_score=8,
                writing_score=8,
                speaking_score=7.5,
                at_test_center=True,
            ),
        ),
        date(2026, 12, 27),
    )

    assert result.proficiency is EnglishProficiency.PROFICIENT
    assert result.points == 10


def test_english_test_must_be_valid_on_invitation_date() -> None:
    result = calculate_english_points(
        ApplicantProfile(
            applicant_id="expired-english",
            english_test=EnglishTestResult(
                test_type=EnglishTestType.IELTS,
                test_date=date(2023, 1, 1),
                listening_score=8,
                reading_score=8,
                writing_score=8,
                speaking_score=8,
                at_test_center=True,
            ),
        ),
        date(2026, 12, 27),
        invitation_date=date(2026, 12, 27),
    )

    assert result.status == "NOT_AWARDED"
    assert result.points == 0
    assert "three years" in result.explanation


def test_component_scores_outside_test_scale_are_unknown_not_zero_points() -> None:
    result = calculate_english_points(
        ApplicantProfile(
            applicant_id="invalid-ielts-scale",
            english_test=EnglishTestResult(
                test_type=EnglishTestType.IELTS,
                test_date=date(2026, 1, 1),
                listening_score=10,
                reading_score=8,
                writing_score=8,
                speaking_score=8,
                at_test_center=True,
            ),
        ),
        date(2026, 12, 27),
    )

    assert result.status == "UNKNOWN"
    assert result.points is None
    assert "maximum" in result.explanation
