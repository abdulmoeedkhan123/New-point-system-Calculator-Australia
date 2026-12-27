"""Verified age points rules from Schedule 6D of the Migration Regulations."""

from datetime import date

from .models import RuleCategory, RuleRecord, VerificationStatus


SOURCE_URL = (
    "https://www.legislation.gov.au/F1996B03551/"
    "2026-12-16/2026-12-16/text/original/epub/"
    "OEBPS/document_3/document_3.html"
)
RULES_VERSION = "MGR1994-C296"


def verified_age_rules() -> tuple[RuleRecord, ...]:
    """Return the official age point bands for the 16 December 2026 compilation."""
    effective_from = date(2026, 12, 16)
    reviewed = date(2026, 12, 27)
    definitions = (
        ("6D11", "Not less than 18 and under 25", 25, 18, 25),
        ("6D12", "Not less than 25 and under 33", 30, 25, 33),
        ("6D13", "Not less than 33 and under 40", 25, 33, 40),
        ("6D14", "Not less than 40 and under 45", 15, 40, 45),
        ("6D15", "Not less than 45", 0, 45, None),
    )
    return tuple(
        RuleRecord(
            rule_id=rule_id,
            rule_name=description,
            category=RuleCategory.AGE,
            description=description,
            points_value=points,
            condition_definition={
                "field": "age",
                "operator": "between",
                "minimum": minimum,
                "maximum_exclusive": maximum,
            },
            effective_from=effective_from,
            effective_to=None,
            source_url=SOURCE_URL,
            verification_status=VerificationStatus.VERIFIED,
            last_reviewed=reviewed,
            rules_version=RULES_VERSION,
        )
        for rule_id, description, points, minimum, maximum in definitions
    )
