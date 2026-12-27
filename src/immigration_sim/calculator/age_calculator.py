"""Calculate the verified Schedule 6D age points category."""

from dataclasses import dataclass
from datetime import date

from ..models.applicant import ApplicantProfile
from ..rules.age_rules import (
    CURRENT_RULES_VERSION,
    CURRENT_SOURCE_URL,
    REFORM_APPLICATION_DATE,
    REFORM_RULES_VERSION,
    RULES_COVERAGE_START,
    verified_age_rules,
)
from ..rules.repository import RuleRepository


@dataclass(frozen=True)
class AgePointsResult:
    """Structured result for the age points category."""

    category: str
    status: str
    points: int | None
    explanation: str
    rules_version: str
    source_url: str
    rule_id: str | None = None


def calculate_age_points(
    profile: ApplicantProfile,
    application_date: date,
) -> AgePointsResult:
    """Evaluate age at invitation using rules for the visa application date."""
    if application_date < RULES_COVERAGE_START:
        return AgePointsResult(
            category="AGE",
            status="NOT_APPLICABLE",
            points=None,
            explanation="Verified rules are not available for this application date.",
            rules_version=CURRENT_RULES_VERSION,
            source_url=CURRENT_SOURCE_URL,
        )

    if application_date >= REFORM_APPLICATION_DATE:
        rules_version = REFORM_RULES_VERSION
    else:
        rules_version = CURRENT_RULES_VERSION
    repository = RuleRepository(verified_age_rules())
    rules = repository.get_rules_for(
        application_date,
        rules_version,
        verified_only=True,
    )

    if profile.age is None:
        return AgePointsResult(
            category="AGE",
            status="UNKNOWN",
            points=None,
            explanation="Age at invitation is missing.",
            rules_version=rules_version,
            source_url=rules[0].source_url,
        )

    for rule in rules:
        condition = rule.condition_definition
        minimum = condition["minimum"]
        maximum = condition["maximum_exclusive"]
        if profile.age >= minimum and (
            maximum is None or profile.age < maximum
        ):
            return AgePointsResult(
                category="AGE",
                status="AWARDED",
                points=rule.points_value,
                explanation=(
                    f"{rule.description}; age is evaluated at the time of invitation."
                ),
                rules_version=rules_version,
                source_url=rule.source_url,
                rule_id=rule.rule_id,
            )

    source_url = rules[0].source_url
    return AgePointsResult(
        category="AGE",
        status="NOT_AWARDED",
        points=0,
        explanation=(
            "No age points are specified for this age under the selected rule set."
        ),
        rules_version=rules_version,
        source_url=source_url,
    )
