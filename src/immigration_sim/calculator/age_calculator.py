"""Calculate the verified Schedule 6D age points category."""

from dataclasses import dataclass
from datetime import date

from ..models.applicant import ApplicantProfile
from ..rules.age_rules import RULES_VERSION, SOURCE_URL, verified_age_rules
from ..rules.models import RuleRecord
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
    assessment_date: date,
) -> AgePointsResult:
    """Evaluate only the official age points category."""
    if profile.age is None:
        return AgePointsResult(
            category="AGE",
            status="UNKNOWN",
            points=None,
            explanation="Applicant age is missing.",
            rules_version=RULES_VERSION,
            source_url=SOURCE_URL,
        )
    if profile.age < 18:
        return AgePointsResult(
            category="AGE",
            status="NOT_ELIGIBLE",
            points=0,
            explanation="The Schedule 6D age rules start at 18 years.",
            rules_version=RULES_VERSION,
            source_url=SOURCE_URL,
        )

    repository = RuleRepository(verified_age_rules())
    rules = repository.get_rules_for(
        assessment_date,
        RULES_VERSION,
        verified_only=True,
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
                explanation=rule.description,
                rules_version=RULES_VERSION,
                source_url=SOURCE_URL,
                rule_id=rule.rule_id,
            )

    return AgePointsResult(
        category="AGE",
        status="NOT_APPLICABLE",
        points=0,
        explanation="No applicable verified age rule was found for this date.",
        rules_version=RULES_VERSION,
        source_url=SOURCE_URL,
    )
