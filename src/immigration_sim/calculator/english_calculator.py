"""Calculate the verified Schedule 6D English language points category."""

from dataclasses import dataclass
from datetime import date

from ..models.applicant import ApplicantProfile, EnglishProficiency
from ..rules.english_rules import (
    CURRENT_RULES_VERSION,
    CURRENT_SOURCE_URL,
    REFORM_APPLICATION_DATE,
    REFORM_RULES_VERSION,
    RULES_COVERAGE_START,
    verified_english_rules,
)
from ..rules.repository import RuleRepository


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


def calculate_english_points(
    profile: ApplicantProfile,
    application_date: date,
) -> EnglishPointsResult:
    """Evaluate an applicant-selected proficiency level."""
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
    proficiency = profile.english_test.proficiency

    if proficiency is EnglishProficiency.UNKNOWN:
        return EnglishPointsResult(
            category="ENGLISH",
            status="UNKNOWN",
            points=None,
            explanation="English proficiency is missing.",
            rules_version=rules_version,
            source_url=rules[0].source_url,
        )

    for rule in rules:
        if rule.condition_definition["proficiency"] == proficiency.value:
            return EnglishPointsResult(
                category="ENGLISH",
                status="AWARDED",
                points=rule.points_value,
                explanation=(
                    f"{rule.description} is specified for this proficiency level "
                    "under the selected rule set."
                ),
                rules_version=rules_version,
                source_url=rule.source_url,
                rule_id=rule.rule_id,
            )

    return EnglishPointsResult(
        category="ENGLISH",
        status="NOT_AWARDED",
        points=0,
        explanation="The competent English level has no points under the selected rule set.",
        rules_version=rules_version,
        source_url=rules[0].source_url,
    )
