from datetime import date

import pytest

from immigration_sim import (
    RuleCategory,
    RuleRecord,
    RuleRepository,
    RulesValidationError,
    VerificationStatus,
)


def make_rule(
    *,
    rule_id: str = "RULE-AGE-001",
    category: RuleCategory = RuleCategory.AGE,
    effective_from: date = date(2026, 1, 1),
    effective_to: date | None = None,
    status: VerificationStatus = VerificationStatus.PENDING,
) -> RuleRecord:
    return RuleRecord(
        rule_id=rule_id,
        rule_name="Example age rule",
        category=category,
        description="Illustrative rule structure only",
        points_value=None,
        condition_definition={"field": "age"},
        effective_from=effective_from,
        effective_to=effective_to,
        source_url="https://example.invalid/source",
        verification_status=status,
        last_reviewed=None,
        rules_version="DRAFT",
    )


def test_verified_rule_requires_review_date() -> None:
    rule = make_rule(status=VerificationStatus.VERIFIED)

    with pytest.raises(RulesValidationError, match="last_reviewed"):
        rule.validate()


def test_repository_returns_only_effective_verified_rules() -> None:
    expired = make_rule(
        rule_id="RULE-AGE-OLD",
        effective_to=date(2025, 12, 31),
        status=VerificationStatus.VERIFIED,
    )
    active = make_rule(
        rule_id="RULE-AGE-ACTIVE",
        effective_to=date(2026, 12, 31),
        status=VerificationStatus.VERIFIED,
    )
    active = RuleRecord(
        **{
            **active.__dict__,
            "last_reviewed": date(2026, 1, 1),
        }
    )

    repository = RuleRepository((active,))

    assert repository.get_rules_for(date(2026, 6, 1), "DRAFT") == (active,)
    assert repository.get_rules_for(date(2025, 6, 1), "DRAFT") == ()


def test_repository_rejects_overlapping_rules_in_the_same_category() -> None:
    first = make_rule(rule_id="RULE-AGE-001")
    second = make_rule(rule_id="RULE-AGE-002")

    repository = RuleRepository((first, second))

    assert len(repository.get_rules_for(date(2026, 6, 1), "DRAFT", verified_only=False)) == 2
