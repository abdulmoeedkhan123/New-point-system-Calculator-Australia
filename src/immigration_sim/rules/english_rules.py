"""Verified Schedule 6D English language points rules."""

from datetime import date

from ..models.applicant import EnglishProficiency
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
    *,
    effective_from: date,
    effective_to: date | None,
    source_url: str,
    rules_version: str,
    proficient_points: int,
    superior_points: int,
) -> tuple[RuleRecord, ...]:
    reviewed = date(2026, 12, 27)
    return (
        RuleRecord(
            rule_id="6D21",
            rule_name="superior English",
            category=RuleCategory.ENGLISH,
            description="Superior English",
            points_value=superior_points,
            condition_definition={"proficiency": EnglishProficiency.SUPERIOR.value},
            effective_from=effective_from,
            effective_to=effective_to,
            source_url=source_url,
            verification_status=VerificationStatus.VERIFIED,
            last_reviewed=reviewed,
            rules_version=rules_version,
        ),
        RuleRecord(
            rule_id="6D22",
            rule_name="proficient English",
            category=RuleCategory.ENGLISH,
            description="Proficient English",
            points_value=proficient_points,
            condition_definition={"proficiency": EnglishProficiency.PROFICIENT.value},
            effective_from=effective_from,
            effective_to=effective_to,
            source_url=source_url,
            verification_status=VerificationStatus.VERIFIED,
            last_reviewed=reviewed,
            rules_version=rules_version,
        ),
    )


def verified_english_rules() -> tuple[RuleRecord, ...]:
    """Return verified English points bands for supported rule sets."""
    return (
        *_make_rules(
            effective_from=RULES_COVERAGE_START,
            effective_to=date(2027, 6, 30),
            source_url=CURRENT_SOURCE_URL,
            rules_version=CURRENT_RULES_VERSION,
            proficient_points=10,
            superior_points=20,
        ),
        *_make_rules(
            effective_from=REFORM_APPLICATION_DATE,
            effective_to=None,
            source_url=REFORM_SOURCE_URL,
            rules_version=REFORM_RULES_VERSION,
            proficient_points=20,
            superior_points=40,
        ),
    )
