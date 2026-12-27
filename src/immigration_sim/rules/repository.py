"""In-memory repository for versioned migration rules."""

from datetime import date

from .models import RuleRecord, RulesValidationError, VerificationStatus


class RuleRepository:
    """Store and retrieve validated migration rules."""

    def __init__(self, rules: tuple[RuleRecord, ...] = ()) -> None:
        self._rules = tuple(rules)
        for rule in self._rules:
            rule.validate()
        self._detect_conflicts()

    def _detect_conflicts(self) -> None:
        ids: set[tuple[str, str]] = set()
        for left in self._rules:
            key = (left.rule_id, left.rules_version)
            if key in ids:
                raise RulesValidationError(
                    f"Duplicate migration rule: {left.rule_id}"
                )
            ids.add(key)

    def get_rules_for(
        self,
        assessment_date: date,
        rules_version: str,
        *,
        verified_only: bool = True,
    ) -> tuple[RuleRecord, ...]:
        """Retrieve effective rules for a date and version."""
        rules = tuple(
            rule
            for rule in self._rules
            if rule.rules_version == rules_version
            and rule.applies_on(assessment_date)
            and (
                not verified_only
                or rule.verification_status is VerificationStatus.VERIFIED
            )
        )
        return rules
