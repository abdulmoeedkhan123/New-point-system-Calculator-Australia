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
        for left in self._rules:
            for right in self._rules:
                if left.rule_id >= right.rule_id:
                    continue
                if left.category != right.category:
                    continue
                if left.rules_version != right.rules_version:
                    continue
                left_end = left.effective_to or date.max
                right_end = right.effective_to or date.max
                if max(left.effective_from, right.effective_from) <= min(
                    left_end,
                    right_end,
                ):
                    raise RulesValidationError(
                        f"Conflicting active rules: {left.rule_id}, {right.rule_id}"
                    )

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
