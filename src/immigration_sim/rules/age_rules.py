"""Verified Schedule 6D age rules for current and scheduled rule sets."""

from datetime import date

from .models import RuleCategory, RuleRecord, VerificationStatus


CURRENT_SOURCE_URL = (
    "https://www.legislation.gov.au/F1996B03551/"
    "2026-12-16/2026-12-16/text/original/epub/"
    "OEBPS/document_3/document_3.html"
)
REFORM_SOURCE_URL = (
    "https://www.legislation.gov.au/F2026L01742/asmade/2026-12-15/"
    "text/original/epub/OEBPS/document_1/document_1.html"
)
CURRENT_RULES_VERSION = "MGR1994-C296"
REFORM_RULES_VERSION = "MGR1994-PTREFORM-2026"
RULES_COVERAGE_START = date(2026, 12, 16)
REFORM_APPLICATION_DATE = date(2027, 7, 1)


def _make_rules(
    definitions: tuple[tuple[str, str, int, int, int | None], ...],
    *,
    effective_from: date,
    effective_to: date | None,
    source_url: str,
    rules_version: str,
) -> tuple[RuleRecord, ...]:
    reviewed = date(2026, 12, 27)
    return tuple(
        RuleRecord(
            rule_id=rule_id,
            rule_name=description,
            category=RuleCategory.AGE,
            description=description,
            points_value=points,
            condition_definition={
                "field": "age_at_invitation",
                "operator": "between",
                "minimum": minimum,
                "maximum_exclusive": maximum,
            },
            effective_from=effective_from,
            effective_to=effective_to,
            source_url=source_url,
            verification_status=VerificationStatus.VERIFIED,
            last_reviewed=reviewed,
            rules_version=rules_version,
        )
        for rule_id, description, points, minimum, maximum in definitions
    )


def verified_age_rules() -> tuple[RuleRecord, ...]:
    """Return verified age bands from both date-effective official rule sets."""
    current_rules = _make_rules(
        (
            ("6D11", "Not less than 18 and under 25", 25, 18, 25),
            ("6D12", "Not less than 25 and under 33", 30, 25, 33),
            ("6D13", "Not less than 33 and under 40", 25, 33, 40),
            ("6D14", "Not less than 40 and under 45", 15, 40, 45),
        ),
        effective_from=RULES_COVERAGE_START,
        effective_to=date(2027, 6, 30),
        source_url=CURRENT_SOURCE_URL,
        rules_version=CURRENT_RULES_VERSION,
    )
    reform_rules = _make_rules(
        (
            ("6D11", "Was 18, 19 or 20 years old", 35, 18, 21),
            ("6D12", "Was 21 to 29 years old", 40, 21, 30),
            ("6D13", "Was 30 to 33 years old", 32, 30, 34),
            ("6D14", "Was 34 to 36 years old", 24, 34, 37),
            ("6D15", "Was 37 to 39 years old", 16, 37, 40),
            ("6D16", "Was 40 or 41 years old", 8, 40, 42),
            ("6D17", "Was 42 or 43 years old", 4, 42, 44),
        ),
        effective_from=REFORM_APPLICATION_DATE,
        effective_to=None,
        source_url=REFORM_SOURCE_URL,
        rules_version=REFORM_RULES_VERSION,
    )
    return (*current_rules, *reform_rules)
