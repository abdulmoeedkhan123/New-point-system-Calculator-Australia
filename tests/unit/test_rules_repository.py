from datetime import date
from dataclasses import replace

import pytest

from immigration_sim import (
    RuleCategory,
    RuleRecord,
    RuleRepository,
    RulesValidationError,
    VerificationStatus,
    verified_schedule6d_rules,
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


def test_repository_rejects_duplicate_rule_id_within_version() -> None:
    first = make_rule(rule_id="RULE-AGE-001")
    second = replace(first, rule_name="Duplicate rule")

    with pytest.raises(RulesValidationError, match="Duplicate migration rule"):
        RuleRepository((first, second))


def test_same_rule_id_is_allowed_across_rule_versions() -> None:
    current = replace(
        make_rule(rule_id="6D11"),
        verification_status=VerificationStatus.VERIFIED,
        last_reviewed=date(2026, 1, 1),
    )
    future = replace(
        current,
        rules_version="NEXT",
        effective_from=date(2027, 1, 1),
        points_value=35,
    )

    repository = RuleRepository((current, future))

    assert repository.get_rules_for(date(2026, 6, 1), "DRAFT") == (current,)
    assert repository.get_rules_for(date(2027, 6, 1), "NEXT") == (future,)


def test_central_schedule6d_catalog_is_valid_and_versioned() -> None:
    rules = verified_schedule6d_rules()
    repository = RuleRepository(rules)

    current = repository.get_rules_for(
        date(2026, 12, 27),
        "MGR1994-C296",
    )
    reform = repository.get_rules_for(
        date(2027, 7, 1),
        "MGR1994-PTREFORM-2026",
    )

    assert current
    assert reform
    assert all(rule.verification_status is VerificationStatus.VERIFIED for rule in rules)


def test_repository_rejects_conflicting_active_conditions() -> None:
    first = RuleRecord(
        **{
            **make_rule(
                rule_id="RULE-AGE-001",
                category=RuleCategory.AGE,
                effective_from=date(2026, 1, 1),
                status=VerificationStatus.VERIFIED,
            ).__dict__,
            "last_reviewed": date(2026, 1, 1),
            "points_value": 30,
        }
    )
    second = replace(
        first,
        rule_id="RULE-AGE-002",
        points_value=25,
    )

    with pytest.raises(RulesValidationError, match="Conflicting migration rules"):
        RuleRepository((first, second))
