"""Calculate the verified Schedule 6D English language points category."""

from dataclasses import dataclass
from datetime import date

from ..models.applicant import ApplicantProfile, EnglishProficiency, EnglishTestType
from ..rules.english_rules import (
    CURRENT_RULES_VERSION,
    CURRENT_SOURCE_URL,
    REFORM_APPLICATION_DATE,
    REFORM_RULES_VERSION,
    RULES_COVERAGE_START,
    verified_english_rules,
)
from ..rules.repository import RuleRepository


NEW_TESTS_START = date(2025, 8, 7)
OLD_TESTS_LAST_VALID = date(2028, 8, 6)
TOEFL_NOT_APPROVED_FROM = date(2023, 7, 26)
TOEFL_APPROVED_FROM = date(2024, 5, 5)
CAMBRIDGE_PAPER_ONLY_FROM = date(2024, 2, 12)
ENGLISH_TEST_INFO_URL = (
    "https://immi.homeaffairs.gov.au/help-support/meeting-our-requirements/"
    "english-language"
)

_SCORE_THRESHOLDS: dict[
    bool,
    dict[EnglishTestType, dict[EnglishProficiency, tuple[int | str, ...]]],
] = {
    False: {
        EnglishTestType.CAMBRIDGE: {
            EnglishProficiency.COMPETENT: (169, 169, 169, 169),
            EnglishProficiency.PROFICIENT: (185, 185, 185, 185),
            EnglishProficiency.SUPERIOR: (200, 200, 200, 200),
        },
        EnglishTestType.IELTS: {
            EnglishProficiency.COMPETENT: (6, 6, 6, 6),
            EnglishProficiency.PROFICIENT: (7, 7, 7, 7),
            EnglishProficiency.SUPERIOR: (8, 8, 8, 8),
        },
        EnglishTestType.OET: {
            EnglishProficiency.COMPETENT: ("B", "B", "B", "B"),
            EnglishProficiency.PROFICIENT: ("B", "B", "B", "B"),
            EnglishProficiency.SUPERIOR: ("A", "A", "A", "A"),
        },
        EnglishTestType.PTE: {
            EnglishProficiency.COMPETENT: (50, 50, 50, 50),
            EnglishProficiency.PROFICIENT: (65, 65, 65, 65),
            EnglishProficiency.SUPERIOR: (79, 79, 79, 79),
        },
        EnglishTestType.TOEFL: {
            EnglishProficiency.COMPETENT: (12, 13, 21, 21),
            EnglishProficiency.PROFICIENT: (24, 24, 27, 23),
            EnglishProficiency.SUPERIOR: (28, 29, 30, 26),
        },
    },
    True: {
        EnglishTestType.CAMBRIDGE: {
            EnglishProficiency.COMPETENT: (163, 163, 170, 179),
            EnglishProficiency.PROFICIENT: (175, 179, 193, 194),
            EnglishProficiency.SUPERIOR: (186, 190, 210, 208),
        },
        EnglishTestType.CELPIP: {
            EnglishProficiency.COMPETENT: (7, 7, 7, 7),
            EnglishProficiency.PROFICIENT: (9, 8, 10, 8),
            EnglishProficiency.SUPERIOR: (10, 10, 12, 10),
        },
        EnglishTestType.IELTS: {
            EnglishProficiency.COMPETENT: (6, 6, 6, 6),
            EnglishProficiency.PROFICIENT: (7, 7, 7, 7),
            EnglishProficiency.SUPERIOR: (8, 8, 8, 8),
        },
        EnglishTestType.LANGUAGECERT: {
            EnglishProficiency.COMPETENT: (57, 60, 64, 70),
            EnglishProficiency.PROFICIENT: (67, 71, 78, 82),
            EnglishProficiency.SUPERIOR: (80, 83, 89, 89),
        },
        EnglishTestType.MET: {
            EnglishProficiency.COMPETENT: (56, 55, 57, 48),
            EnglishProficiency.PROFICIENT: (61, 63, 74, 59),
        },
        EnglishTestType.OET: {
            EnglishProficiency.COMPETENT: (290, 310, 290, 330),
            EnglishProficiency.PROFICIENT: (350, 360, 380, 360),
            EnglishProficiency.SUPERIOR: (390, 400, 420, 400),
        },
        EnglishTestType.PTE: {
            EnglishProficiency.COMPETENT: (47, 48, 51, 54),
            EnglishProficiency.PROFICIENT: (58, 59, 69, 76),
            EnglishProficiency.SUPERIOR: (69, 70, 85, 88),
        },
        EnglishTestType.TOEFL: {
            EnglishProficiency.COMPETENT: (16, 16, 19, 19),
            EnglishProficiency.PROFICIENT: (22, 22, 26, 24),
            EnglishProficiency.SUPERIOR: (26, 27, 30, 28),
        },
    },
}


@dataclass(frozen=True)
class EnglishPointsResult:
    """Structured result for the English language points category."""

    category: str
    status: str
    points: int | None
    explanation: str
    rules_version: str
    source_url: str
    rule_id: str | None = None
    proficiency: EnglishProficiency = EnglishProficiency.UNKNOWN
    component_thresholds: tuple[int | str, ...] | None = None


def calculate_english_points(
    profile: ApplicantProfile,
    application_date: date,
    invitation_date: date | None = None,
) -> EnglishPointsResult:
    """Infer English proficiency from official test thresholds and award points."""
    invitation_date = invitation_date or application_date
    if application_date < RULES_COVERAGE_START:
        return EnglishPointsResult(
            category="ENGLISH",
            status="NOT_APPLICABLE",
            points=None,
            explanation="Verified rules are not available for this application date.",
            rules_version=CURRENT_RULES_VERSION,
            source_url=CURRENT_SOURCE_URL,
        )

    rules_version = (
        REFORM_RULES_VERSION
        if application_date >= REFORM_APPLICATION_DATE
        else CURRENT_RULES_VERSION
    )
    repository = RuleRepository(verified_english_rules())
    rules = repository.get_rules_for(application_date, rules_version, verified_only=True)
    result = profile.english_test
    points_by_proficiency = {
        EnglishProficiency.COMPETENT: 0,
        EnglishProficiency.BELOW_COMPETENT: 0,
        **{
            EnglishProficiency(rule.condition_definition["proficiency"]): (
                rule.points_value or 0
            )
            for rule in rules
        },
    }
    components = (
        result.listening_score,
        result.reading_score,
        result.writing_score,
        result.speaking_score,
    )
    if (
        result.proficiency is not EnglishProficiency.UNKNOWN
        and all(score is None for score in components)
        and result.test_type is EnglishTestType.UNKNOWN
    ):
        points = points_by_proficiency[result.proficiency]
        applicable_rule = next(
            (
                rule
                for rule in rules
                if rule.condition_definition["proficiency"]
                == result.proficiency.value
            ),
            None,
        )
        return EnglishPointsResult(
            category="ENGLISH",
            status="AWARDED" if points else "NOT_AWARDED",
            points=points,
            explanation=(
                f"Self-reported {result.proficiency.value.replace('_', ' ')} "
                "English level; test evidence was not supplied for verification."
            ),
            rules_version=rules_version,
            source_url=applicable_rule.source_url if applicable_rule else ENGLISH_TEST_INFO_URL,
            rule_id=applicable_rule.rule_id if applicable_rule else None,
            proficiency=result.proficiency,
        )
    if (
        result.test_type is EnglishTestType.UNKNOWN
        or result.test_date is None
        or any(score is None for score in components)
        or result.at_test_center is None
        or (result.test_type is EnglishTestType.TOEFL and result.test_date >= NEW_TESTS_START
            and result.toefl_for_australia is None)
    ):
        return EnglishPointsResult(
            category="ENGLISH",
            status="UNKNOWN",
            points=None,
            explanation=(
                "Provide the test type, test date, all four component scores, and "
                "confirm that the test was taken at a secure test centre."
            ),
            rules_version=rules_version,
            source_url=ENGLISH_TEST_INFO_URL,
        )

    test_is_new = result.test_date >= NEW_TESTS_START
    if result.at_test_center is False:
        reason = "English tests taken online or at home are not accepted."
        return _no_english_points(reason, rules_version)
    if test_is_new and result.test_type not in _SCORE_THRESHOLDS[True]:
        return _no_english_points(
            "This test type is not listed for tests taken on or after 7 August 2025.",
            rules_version,
        )
    if not test_is_new and result.test_type not in _SCORE_THRESHOLDS[False]:
        return _no_english_points(
            "This test type was not listed for tests taken before 7 August 2025.",
            rules_version,
        )
    if result.test_date > invitation_date:
        return _no_english_points(
            "The English test date is after the expected invitation date.",
            rules_version,
        )
    if result.test_date < _three_years_before(invitation_date):
        return _no_english_points(
            "The test is more than three years before the expected invitation date.",
            rules_version,
        )
    if not test_is_new and invitation_date > OLD_TESTS_LAST_VALID:
        return _no_english_points(
            "Results from tests taken before 7 August 2025 are not accepted after 6 August 2028.",
            rules_version,
        )
    if (
        result.test_type is EnglishTestType.TOEFL
        and TOEFL_NOT_APPROVED_FROM <= result.test_date < TOEFL_APPROVED_FROM
    ):
        return _no_english_points(
            "TOEFL iBT was not approved for tests taken from 26 July 2023 through 4 May 2024.",
            rules_version,
        )
    if (
        result.test_type is EnglishTestType.TOEFL
        and test_is_new
        and result.toefl_for_australia is False
    ):
        return _no_english_points(
            "The TOEFL iBT result must be registered under 'Taking TOEFL for Australia'.",
            rules_version,
        )
    if (
        result.test_type is EnglishTestType.CAMBRIDGE
        and CAMBRIDGE_PAPER_ONLY_FROM <= result.test_date < NEW_TESTS_START
    ):
        if result.cambridge_paper_based is None:
            return EnglishPointsResult(
                category="ENGLISH",
                status="UNKNOWN",
                points=None,
                explanation=(
                    "Confirm whether this Cambridge C1 Advanced test was paper-based; "
                    "that format was required during this date range."
                ),
                rules_version=rules_version,
                source_url=ENGLISH_TEST_INFO_URL,
            )
        if result.cambridge_paper_based is False:
            return _no_english_points(
                "Cambridge C1 Advanced tests in this date range had to be paper-based.",
                rules_version,
            )

    parsed_scores = tuple(_numeric_score(score) for score in components)
    if any(score is None for score in parsed_scores):
        return EnglishPointsResult(
            category="ENGLISH",
            status="UNKNOWN",
            points=None,
            explanation="One or more English test component scores are invalid.",
            rules_version=rules_version,
            source_url=ENGLISH_TEST_INFO_URL,
        )
    uses_oet_grades = result.test_type is EnglishTestType.OET and not test_is_new
    if uses_oet_grades != all(
        isinstance(score, str) and score.upper() in {"A", "B", "C", "D", "E"}
        for score in components
    ):
        return _unknown_english_scores(
            "Use letter grades for OET tests before 7 August 2025 and numeric scores otherwise.",
            rules_version,
        )
    if not uses_oet_grades:
        maximum_scores = {
            EnglishTestType.CAMBRIDGE: 210,
            EnglishTestType.CELPIP: 12,
            EnglishTestType.IELTS: 9,
            EnglishTestType.LANGUAGECERT: 100,
            EnglishTestType.MET: 80,
            EnglishTestType.OET: 500,
            EnglishTestType.PTE: 90,
            EnglishTestType.TOEFL: 30,
        }
        maximum_score = maximum_scores[result.test_type]
        if any(score > maximum_score for score in parsed_scores if score is not None):
            return _unknown_english_scores(
                f"One or more component scores exceed the maximum for {result.test_type.value.upper()}.",
                rules_version,
            )

    thresholds_by_level = _SCORE_THRESHOLDS[test_is_new][result.test_type]
    achieved = EnglishProficiency.UNKNOWN
    achieved_thresholds: tuple[int | str, ...] | None = None
    for proficiency in (
        EnglishProficiency.SUPERIOR,
        EnglishProficiency.PROFICIENT,
        EnglishProficiency.COMPETENT,
    ):
        thresholds = thresholds_by_level.get(proficiency)
        if thresholds and all(
            _meets_threshold(score, threshold)
            for score, threshold in zip(parsed_scores, thresholds, strict=True)
        ):
            achieved = proficiency
            achieved_thresholds = thresholds
            break

    points = points_by_proficiency.get(achieved, 0)
    applicable_rule = next(
        (
            rule
            for rule in rules
            if rule.condition_definition["proficiency"] == achieved.value
        ),
        None,
    )
    explanation = (
        f"All four component scores meet the {achieved.value} threshold for "
        f"{'tests from 7 August 2025' if test_is_new else 'tests taken by 6 August 2025'}."
        if achieved is not EnglishProficiency.UNKNOWN
        else "The submitted test scores do not meet the competent English threshold."
    )
    return EnglishPointsResult(
        category="ENGLISH",
        status="AWARDED" if points else "NOT_AWARDED",
        points=points,
        explanation=explanation,
        rules_version=rules_version,
        source_url=(
            applicable_rule.source_url
            if applicable_rule
            else ENGLISH_TEST_INFO_URL
        ),
        rule_id=applicable_rule.rule_id if applicable_rule else None,
        proficiency=achieved,
        component_thresholds=achieved_thresholds,
    )


def _three_years_before(value: date) -> date:
    try:
        return value.replace(year=value.year - 3)
    except ValueError:
        return value.replace(year=value.year - 3, day=28)


def _numeric_score(score: float | str | None) -> float | None:
    if score is None:
        return None
    if isinstance(score, str) and score.upper() in {"A", "B", "C", "D", "E"}:
        return float({"A": 5, "B": 4, "C": 3, "D": 2, "E": 1}[score.upper()])
    try:
        return float(score)
    except (TypeError, ValueError):
        return None


def _meets_threshold(score: float | None, threshold: int | str) -> bool:
    if score is None:
        return False
    if isinstance(threshold, str):
        return score >= {"A": 5, "B": 4, "C": 3, "D": 2, "E": 1}[threshold]
    return score >= threshold


def _no_english_points(reason: str, rules_version: str) -> EnglishPointsResult:
    return EnglishPointsResult(
        category="ENGLISH",
        status="NOT_AWARDED",
        points=0,
        explanation=reason,
        rules_version=rules_version,
        source_url=ENGLISH_TEST_INFO_URL,
    )


def _unknown_english_scores(
    explanation: str,
    rules_version: str,
) -> EnglishPointsResult:
    return EnglishPointsResult(
        category="ENGLISH",
        status="UNKNOWN",
        points=None,
        explanation=explanation,
        rules_version=rules_version,
        source_url=ENGLISH_TEST_INFO_URL,
    )
