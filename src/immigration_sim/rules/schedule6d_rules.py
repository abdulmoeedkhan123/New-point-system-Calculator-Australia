"""Central Schedule 6D rule catalog for supported application rule sets."""

from datetime import date

from .age_rules import (
    CURRENT_RULES_VERSION,
    CURRENT_SOURCE_URL,
    REFORM_APPLICATION_DATE,
    REFORM_RULES_VERSION,
    RULES_COVERAGE_START,
)
from .age_rules import REFORM_SOURCE_URL
from .models import RuleCategory, RuleRecord, VerificationStatus

REVIEWED = date(2026, 12, 27)
CURRENT_MINIMUM_POINTS_THRESHOLD = 65


def _rule(
    rule_id: str,
    name: str,
    category: RuleCategory,
    points: int,
    rules_version: str,
    effective_to: date | None,
    condition: dict,
) -> RuleRecord:
    source_url = (
        REFORM_SOURCE_URL
        if rules_version == REFORM_RULES_VERSION
        else CURRENT_SOURCE_URL
    )
    return RuleRecord(
        rule_id=rule_id,
        rule_name=name,
        category=category,
        description=name,
        points_value=points,
        condition_definition=condition,
        effective_from=(
            REFORM_APPLICATION_DATE
            if rules_version == REFORM_RULES_VERSION
            else RULES_COVERAGE_START
        ),
        effective_to=effective_to,
        source_url=source_url,
        verification_status=VerificationStatus.VERIFIED,
        last_reviewed=REVIEWED,
        rules_version=rules_version,
    )


def verified_schedule6d_rules() -> tuple[RuleRecord, ...]:
    """Return the centrally registered positive-point Schedule 6D rules."""
    rules: list[RuleRecord] = []
    for version, effective_to in (
        (CURRENT_RULES_VERSION, date(2027, 6, 30)),
        (REFORM_RULES_VERSION, None),
    ):
        reformed = version == REFORM_RULES_VERSION

        if reformed:
            rules.extend(
                (
                    _rule("6D31", "Reformed Skill Level 1 employment", RuleCategory.OVERSEAS_EMPLOYMENT, 20, version, effective_to, {"skill_level": 1, "minimum_months": 24}),
                    _rule("6D32", "Reformed Skill Level 2 employment", RuleCategory.OVERSEAS_EMPLOYMENT, 10, version, effective_to, {"skill_level": 2, "minimum_months": 24}),
                    _rule("6D41", "Reformed priority-skills education", RuleCategory.EDUCATION, 50, version, effective_to, {"priority_skills": True}),
                    _rule("6D42", "Reformed recognised doctorate", RuleCategory.EDUCATION, 50, version, effective_to, {"education_level": "doctorate"}),
                    _rule("6D43", "Reformed recognised bachelor or honours/master", RuleCategory.EDUCATION, 20, version, effective_to, {"education_level": ["bachelor", "honours_masters"]}),
                    _rule("6D44", "Reformed Australian diploma", RuleCategory.EDUCATION, 10, version, effective_to, {"education_level": "diploma", "australian": True}),
                    _rule("6D45", "Reformed Australian trade qualification", RuleCategory.EDUCATION, 10, version, effective_to, {"trade_qualification": True, "australian": True}),
                    _rule("6D46", "Reformed assessing-authority qualification", RuleCategory.EDUCATION, 10, version, effective_to, {"assessing_authority_suitable": True}),
                    _rule("6D51", "Reformed Australian study", RuleCategory.AUSTRALIAN_STUDY, 5, version, effective_to, {"requirement_met": True}),
                    _rule("6D61", "Reformed credentialled community language", RuleCategory.COMMUNITY_LANGUAGE, 5, version, effective_to, {"credentialled": True}),
                    _rule("6D71", "Reformed regional study", RuleCategory.REGIONAL_STUDY, 5, version, effective_to, {"regional_study": True, "australian_study": True}),
                    _rule("6D81", "Reformed single or no eligible partner", RuleCategory.PARTNER, 20, version, effective_to, {"partner_status": "single"}),
                    _rule("6D82", "Reformed partner doctorate", RuleCategory.PARTNER, 10, version, effective_to, {"partner_education": "doctorate"}),
                    _rule("6D83", "Reformed partner doctorate and superior English", RuleCategory.PARTNER, 20, version, effective_to, {"partner_education": "doctorate", "english": "superior"}),
                    _rule("6D84", "Reformed partner doctorate and proficient English", RuleCategory.PARTNER, 15, version, effective_to, {"partner_education": "doctorate", "english": "proficient"}),
                    _rule("6D85", "Reformed partner bachelor or honours/master", RuleCategory.PARTNER, 5, version, effective_to, {"partner_education": ["bachelor", "honours_masters"]}),
                    _rule("6D86", "Reformed partner bachelor and superior English", RuleCategory.PARTNER, 15, version, effective_to, {"partner_education": ["bachelor", "honours_masters"], "english": "superior"}),
                    _rule("6D87", "Reformed partner bachelor and proficient English", RuleCategory.PARTNER, 10, version, effective_to, {"partner_education": ["bachelor", "honours_masters"], "english": "proficient"}),
                    _rule("6D88", "Reformed partner superior English", RuleCategory.PARTNER, 10, version, effective_to, {"partner_english": "superior"}),
                    _rule("6D89", "Reformed partner proficient English", RuleCategory.PARTNER, 5, version, effective_to, {"partner_english": "proficient"}),
                    _rule("6D91", "Reformed Group 1 nomination", RuleCategory.NOMINATION, 5, version, effective_to, {"subclass": "190", "nomination_group": 1}),
                    _rule("6D92", "Reformed Group 2 nomination", RuleCategory.NOMINATION, 10, version, effective_to, {"subclass": "190", "nomination_group": 2}),
                    _rule("6D93", "Reformed Group 3 nomination", RuleCategory.NOMINATION, 15, version, effective_to, {"subclass": "190", "nomination_group": 3}),
                    _rule("6D94", "Reformed Group 4 nomination", RuleCategory.NOMINATION, 20, version, effective_to, {"subclass": "190", "nomination_group": 4}),
                    _rule("6D95", "Reformed Group 5 nomination", RuleCategory.NOMINATION, 25, version, effective_to, {"subclass": "190", "nomination_group": 5}),
                    _rule("6D101", "Reformed Group 1 regional sponsorship", RuleCategory.NOMINATION, 5, version, effective_to, {"subclass": "491", "nomination_group": 1}),
                    _rule("6D102", "Reformed Group 2 regional sponsorship", RuleCategory.NOMINATION, 10, version, effective_to, {"subclass": "491", "nomination_group": 2}),
                    _rule("6D103", "Reformed Group 3 regional sponsorship", RuleCategory.NOMINATION, 15, version, effective_to, {"subclass": "491", "nomination_group": 3}),
                    _rule("6D104", "Reformed Group 4 regional sponsorship", RuleCategory.NOMINATION, 20, version, effective_to, {"subclass": "491", "nomination_group": 4}),
                    _rule("6D105", "Reformed Group 5 regional sponsorship", RuleCategory.NOMINATION, 25, version, effective_to, {"subclass": "491", "nomination_group": 5}),
                )
            )
        else:
            rules.extend(
                (
                    _rule("6D31", "Overseas skilled employment 3 years", RuleCategory.OVERSEAS_EMPLOYMENT, 5, version, effective_to, {"minimum_years": 3}),
                    _rule("6D32", "Overseas skilled employment 5 years", RuleCategory.OVERSEAS_EMPLOYMENT, 10, version, effective_to, {"minimum_years": 5}),
                    _rule("6D33", "Overseas skilled employment 8 years", RuleCategory.OVERSEAS_EMPLOYMENT, 15, version, effective_to, {"minimum_years": 8}),
                    _rule("6D41", "Australian skilled employment 1 year", RuleCategory.AUSTRALIAN_EMPLOYMENT, 5, version, effective_to, {"minimum_years": 1}),
                    _rule("6D42", "Australian skilled employment 3 years", RuleCategory.AUSTRALIAN_EMPLOYMENT, 10, version, effective_to, {"minimum_years": 3}),
                    _rule("6D43", "Australian skilled employment 5 years", RuleCategory.AUSTRALIAN_EMPLOYMENT, 15, version, effective_to, {"minimum_years": 5}),
                    _rule("6D44", "Australian skilled employment 8 years", RuleCategory.AUSTRALIAN_EMPLOYMENT, 20, version, effective_to, {"minimum_years": 8}),
                    _rule("6D51", "Employment combined points cap", RuleCategory.OVERSEAS_EMPLOYMENT, 20, version, effective_to, {"maximum_combined_points": 20}),
                    _rule("6D61", "Professional Year", RuleCategory.PROFESSIONAL_YEAR, 5, version, effective_to, {"completed": True}),
                    _rule("6D71", "Doctoral qualification", RuleCategory.EDUCATION, 20, version, effective_to, {"education_level": "doctorate"}),
                    _rule("6D72", "Bachelor or honours/master qualification", RuleCategory.EDUCATION, 15, version, effective_to, {"education_level": ["bachelor", "honours_masters"]}),
                    _rule("6D73", "Australian diploma", RuleCategory.EDUCATION, 10, version, effective_to, {"education_level": "diploma", "australian": True}),
                    _rule("6D74", "Australian trade qualification", RuleCategory.EDUCATION, 10, version, effective_to, {"trade_qualification": True, "australian": True}),
                    _rule("6D75", "Assessing-authority suitable qualification", RuleCategory.EDUCATION, 10, version, effective_to, {"assessing_authority_suitable": True}),
                    _rule("6D7A1", "Specialist education", RuleCategory.SPECIALIST_EDUCATION, 10, version, effective_to, {"qualification": True}),
                    _rule("6D81", "Australian study requirement", RuleCategory.AUSTRALIAN_STUDY, 5, version, effective_to, {"requirement_met": True}),
                    _rule("6D91", "Credentialled community language", RuleCategory.COMMUNITY_LANGUAGE, 5, version, effective_to, {"credentialled": True}),
                    _rule("6D101", "Regional study", RuleCategory.REGIONAL_STUDY, 5, version, effective_to, {"regional_study": True, "australian_study": True}),
                    _rule("6D112", "No eligible partner or Australian-partner points", RuleCategory.PARTNER, 10, version, effective_to, {"partner_status": ["single", "australian_citizen_or_pr"]}),
                    _rule("6D111", "Skilled under-45 partner", RuleCategory.PARTNER, 10, version, effective_to, {"skilled": True, "age_below": 45, "competent_english": True}),
                    _rule("6D113", "Competent-English partner", RuleCategory.PARTNER, 5, version, effective_to, {"competent_english": True, "same_subclass_applicant": True}),
                    _rule("6D121", "Subclass 190 nomination", RuleCategory.NOMINATION, 5, version, effective_to, {"subclass": "190"}),
                    _rule("6D131", "Subclass 491 nomination or sponsorship", RuleCategory.NOMINATION, 15, version, effective_to, {"subclass": "491"}),
                )
            )
    return tuple(rules)
