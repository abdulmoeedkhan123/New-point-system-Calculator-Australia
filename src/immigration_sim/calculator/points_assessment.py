"""Complete Schedule 6D points assessments for GSM visa subclasses."""

from dataclasses import dataclass
from datetime import date

from ..models.applicant import (
    ApplicantProfile,
    EducationLevel,
    EnglishProficiency,
    PartnerStatus,
)
from ..rules.age_rules import (
    CURRENT_RULES_VERSION,
    CURRENT_SOURCE_URL,
    REFORM_APPLICATION_DATE,
    REFORM_RULES_VERSION,
    RULES_COVERAGE_START,
    verified_age_rules,
)
from ..rules.english_rules import verified_english_rules
from ..rules.models import RuleCategory, RuleRecord, RulesValidationError
from ..rules.repository import RuleRepository
from ..rules.schedule6d_rules import verified_schedule6d_rules
from .age_calculator import calculate_age_points
from .english_calculator import calculate_english_points


SUPPORTED_SUBCLASSES = ("189", "190", "491")
REFORM_SOURCE_URL = (
    "https://www.legislation.gov.au/F2026L01742/asmade/2026-12-15/"
    "text/original/epub/OEBPS/document_1/document_1.html"
)


@dataclass(frozen=True)
class CategoryPoints:
    """One category's points, evaluation state, and legal source."""

    category: str
    points: int | None
    status: str
    explanation: str
    rule_ids: tuple[str, ...]
    source_url: str
    maximum_points: int = 0


@dataclass(frozen=True)
class PointsAssessment:
    """Transparent total and category results for one subclass."""

    subclass: str
    application_date: date
    invitation_date: date
    rules_version: str
    status: str
    total_points: int | None
    known_points: int
    categories: tuple[CategoryPoints, ...]
    maximum_possible_points: int = 0


def calculate_points_assessment(
    profile: ApplicantProfile,
    subclass: str,
    application_date: date,
    invitation_date: date,
) -> PointsAssessment:
    """Calculate every applicable Schedule 6D category for a visa subclass."""
    if subclass not in SUPPORTED_SUBCLASSES:
        raise ValueError(f"Unsupported skilled visa subclass: {subclass}")
    if invitation_date > date.max:
        raise ValueError("Invalid invitation date")
    if invitation_date < application_date:
        raise ValueError("Invitation date cannot be before the application date")
    profile.validate()
    rules_version = (
        REFORM_RULES_VERSION
        if application_date >= REFORM_APPLICATION_DATE
        else CURRENT_RULES_VERSION
    )
    source_url = (
        REFORM_SOURCE_URL
        if rules_version == REFORM_RULES_VERSION
        else CURRENT_SOURCE_URL
    )

    if application_date < RULES_COVERAGE_START:
        categories = tuple(
            _unknown(category, "Verified rules are unavailable for this date.", source_url)
            for category in _category_names(rules_version)
        )
        return PointsAssessment(
            subclass=subclass,
            application_date=application_date,
            invitation_date=invitation_date,
            rules_version=rules_version,
            status="INCOMPLETE",
            total_points=None,
            known_points=0,
            categories=categories,
            maximum_possible_points=0,
        )

    age = calculate_age_points(profile, application_date)
    english = calculate_english_points(profile, application_date, invitation_date)
    categories: list[CategoryPoints] = [
        CategoryPoints(
            category="AGE",
            points=age.points,
            status=age.status,
            explanation=age.explanation,
            rule_ids=(age.rule_id,) if age.rule_id else (),
            source_url=age.source_url,
            maximum_points=(
                _maximum_rule_points(application_date, rules_version, "age")
                if age.points is None
                else age.points
            ),
        ),
        CategoryPoints(
            category="ENGLISH",
            points=english.points,
            status=english.status,
            explanation=english.explanation,
            rule_ids=(english.rule_id,) if english.rule_id else (),
            source_url=english.source_url,
            maximum_points=(
                _maximum_rule_points(application_date, rules_version, "english")
                if english.points is None
                else english.points
            ),
        ),
    ]

    if rules_version == CURRENT_RULES_VERSION:
        categories.extend(
            (
                _current_employment(profile, source_url),
                _current_education(profile, source_url),
                _boolean_category(
                    "SPECIALIST_EDUCATION",
                    profile.qualification.specialist_education,
                    "6D7A1",
                    source_url,
                    CURRENT_RULES_VERSION,
                ),
                _boolean_category(
                    "AUSTRALIAN_STUDY",
                    profile.qualification.australian_study_requirement,
                    "6D81",
                    source_url,
                    CURRENT_RULES_VERSION,
                ),
                _boolean_category(
                    "PROFESSIONAL_YEAR",
                    profile.qualification.professional_year,
                    "6D61",
                    source_url,
                    CURRENT_RULES_VERSION,
                ),
                _boolean_category(
                    "COMMUNITY_LANGUAGE",
                    profile.qualification.credentialled_community_language,
                    "6D91",
                    source_url,
                    CURRENT_RULES_VERSION,
                ),
                _regional_study(profile, subclass, source_url, is_reform=False),
                _current_partner(profile, source_url),
                _current_nomination(profile, subclass, source_url),
            )
        )
    else:
        categories.extend(
            (
                _reformed_employment(profile, source_url),
                _reformed_education(profile, source_url),
                _boolean_category(
                    "AUSTRALIAN_STUDY",
                    profile.qualification.australian_study_requirement,
                    "6D51",
                    source_url,
                    REFORM_RULES_VERSION,
                ),
                _boolean_category(
                    "COMMUNITY_LANGUAGE",
                    profile.qualification.credentialled_community_language,
                    "6D61",
                    source_url,
                    REFORM_RULES_VERSION,
                ),
                _regional_study(profile, subclass, source_url, is_reform=True),
                _reformed_partner(profile, source_url),
                _reformed_nomination(profile, subclass, source_url),
            )
        )

    result_categories = tuple(categories)
    _validate_category_rule_traceability(
        result_categories,
        application_date,
        rules_version,
    )
    known_points = sum(
        category.points for category in result_categories if category.points is not None
    )
    is_complete = all(category.points is not None for category in result_categories)
    return PointsAssessment(
        subclass=subclass,
        application_date=application_date,
        invitation_date=invitation_date,
        rules_version=rules_version,
        status="COMPLETE" if is_complete else "INCOMPLETE",
        total_points=known_points if is_complete else None,
        known_points=known_points,
        categories=result_categories,
        maximum_possible_points=sum(
            category.maximum_points for category in result_categories
        ),
    )


def _validate_category_rule_traceability(
    categories: tuple[CategoryPoints, ...],
    application_date: date,
    rules_version: str,
) -> None:
    """Require every awarded rule identifier to exist in the effective catalog."""
    catalog = (
        *verified_age_rules(),
        *verified_english_rules(),
        *verified_schedule6d_rules(),
    )
    repository = RuleRepository(catalog)
    effective_rules = repository.get_rules_for(
        application_date,
        rules_version,
        verified_only=True,
    )
    effective_ids = {rule.rule_id for rule in effective_rules}

    for category in categories:
        missing = tuple(
            rule_id
            for rule_id in category.rule_ids
            if rule_id not in effective_ids
        )
        if missing:
            raise RulesValidationError(
                f"{category.category} references missing or ineffective rules: "
                + ", ".join(missing)
            )


def _category_names(rules_version: str) -> tuple[str, ...]:
    names = ["AGE", "ENGLISH", "EMPLOYMENT", "EDUCATION"]
    if rules_version == CURRENT_RULES_VERSION:
        names.extend(
            [
                "SPECIALIST_EDUCATION",
                "AUSTRALIAN_STUDY",
                "PROFESSIONAL_YEAR",
                "COMMUNITY_LANGUAGE",
                "REGIONAL_STUDY",
            ]
        )
        names.extend(["PARTNER", "NOMINATION"])
    else:
        names.extend(
            [
                "AUSTRALIAN_STUDY",
                "COMMUNITY_LANGUAGE",
                "REGIONAL_STUDY",
                "PARTNER",
                "NOMINATION",
            ]
        )
    return tuple(names)


def _maximum_rule_points(
    application_date: date,
    rules_version: str,
    category: str,
) -> int:
    """Return the highest effective centrally registered award for a category."""
    catalog = (
        *verified_age_rules(),
        *verified_english_rules(),
        *verified_schedule6d_rules(),
    )
    rules = RuleRepository(catalog).get_rules_for(
        application_date,
        rules_version,
        verified_only=True,
    )
    category_values = (
        rule
        for rule in rules
        if rule.category.value == category and rule.points_value is not None
    )
    return max((rule.points_value for rule in category_values), default=0)


def _central_rule(rule_id: str, rules_version: str) -> RuleRecord:
    catalog = (
        *verified_age_rules(),
        *verified_english_rules(),
        *verified_schedule6d_rules(),
    )
    try:
        return next(
            rule
            for rule in catalog
            if rule.rule_id == rule_id
            and rule.rules_version == rules_version
            and rule.points_value is not None
        )
    except StopIteration as error:
        raise RulesValidationError(
            f"Rule {rule_id} is missing from {rules_version}."
        ) from error


def _central_points(rule_id: str, rules_version: str) -> int:
    points = _central_rule(rule_id, rules_version).points_value
    if points is None:
        raise RulesValidationError(f"Rule {rule_id} has no points value.")
    return points


def _category_rules(
    rules_version: str,
    category: RuleCategory,
) -> tuple[RuleRecord, ...]:
    catalog = (
        *verified_age_rules(),
        *verified_english_rules(),
        *verified_schedule6d_rules(),
    )
    return tuple(
        rule
        for rule in catalog
        if rule.rules_version == rules_version
        and rule.category is category
        and rule.points_value is not None
    )


def _nomination_rule(
    rules_version: str,
    subclass: str,
    group: int,
) -> RuleRecord:
    try:
        return next(
            rule
            for rule in _category_rules(rules_version, RuleCategory.NOMINATION)
            if rule.condition_definition.get("subclass") == subclass
            and rule.condition_definition.get("nomination_group") == group
        )
    except StopIteration as error:
        raise RulesValidationError(
            f"No nomination rule for subclass {subclass}, group {group}, "
            f"and version {rules_version}."
        ) from error


def _current_employment(
    profile: ApplicantProfile,
    source_url: str,
) -> CategoryPoints:
    overseas = profile.employment.overseas_years
    australian = profile.employment.australian_years
    overseas_tiers = tuple(
        (
            rule.condition_definition["minimum_years"],
            _central_points(rule.rule_id, CURRENT_RULES_VERSION),
            rule.rule_id,
        )
        for rule in sorted(
            _category_rules(
                CURRENT_RULES_VERSION,
                RuleCategory.OVERSEAS_EMPLOYMENT,
            ),
            key=lambda item: item.condition_definition.get("minimum_years", 0),
            reverse=True,
        )
        if "minimum_years" in rule.condition_definition
    )
    australian_tiers = tuple(
        (
            rule.condition_definition["minimum_years"],
            _central_points(rule.rule_id, CURRENT_RULES_VERSION),
            rule.rule_id,
        )
        for rule in sorted(
            _category_rules(
                CURRENT_RULES_VERSION,
                RuleCategory.AUSTRALIAN_EMPLOYMENT,
            ),
            key=lambda item: item.condition_definition["minimum_years"],
            reverse=True,
        )
    )
    overseas_points, overseas_rule = _tier_points(
        overseas or 0, overseas_tiers
    )
    australian_points, australian_rule = _tier_points(
        australian or 0, australian_tiers
    )
    employment_cap = _central_rule(
        "6D51", CURRENT_RULES_VERSION
    ).condition_definition["maximum_combined_points"]
    if overseas is None or australian is None:
        overseas_points, overseas_rule = (
            _tier_points(overseas, overseas_tiers)
            if overseas is not None
            else (0, "")
        )
        australian_points, australian_rule = (
            _tier_points(australian, australian_tiers)
            if australian is not None
            else (0, "")
        )
        known_points = min(overseas_points + australian_points, employment_cap)
        known_rules = tuple(
            rule for rule in (overseas_rule, australian_rule) if rule
        )
        return CategoryPoints(
            category="EMPLOYMENT",
            points=known_points,
            status="UNKNOWN",
            explanation=(
                "Known qualifying employment contributes the subtotal shown. "
                "Enter both overseas and Australian work periods to complete this category."
            ),
            rule_ids=known_rules,
            source_url=source_url,
            maximum_points=employment_cap,
        )
    combined = overseas_points + australian_points
    rules = tuple(rule for rule in (overseas_rule, australian_rule) if rule)
    if combined > employment_cap:
        return _awarded(
            "EMPLOYMENT",
            employment_cap,
            "Overseas and Australian employment points are combined and capped.",
            (*rules, "6D51"),
            source_url,
        )
    return _awarded(
        "EMPLOYMENT",
        combined,
        "Points reflect eligible employment in the nominated or closely related skilled occupation during the 10 years before invitation.",
        rules,
        source_url,
    )


def _reformed_employment(
    profile: ApplicantProfile,
    source_url: str,
) -> CategoryPoints:
    years = profile.employment.overseas_years
    australian = profile.employment.australian_years
    skill_level = profile.occupation_skill_level
    level_1_rule = _central_rule("6D31", REFORM_RULES_VERSION)
    level_2_rule = _central_rule("6D32", REFORM_RULES_VERSION)
    if years is None or australian is None:
        maximum_points = (
            0
            if skill_level in (3, 4, 5)
            else level_2_rule.points_value
            if skill_level == 2
            else level_1_rule.points_value
        )
        return _unknown(
            "EMPLOYMENT",
            "Enter qualifying skilled employment years in the previous 10 years for both overseas and Australian work.",
            source_url,
            maximum_points=maximum_points,
        )
    total_years = years + australian
    minimum_years = level_1_rule.condition_definition["minimum_months"] / 12
    if total_years < minimum_years:
        return _awarded(
            "EMPLOYMENT",
            0,
            "Fewer than 24 months of qualifying employment were entered.",
            (),
            source_url,
        )
    if skill_level is None:
        return _unknown(
            "EMPLOYMENT",
            "The reformed work category needs the nominated occupation's ANZSCO skill level.",
            source_url,
            maximum_points=level_1_rule.points_value or 0,
        )
    if skill_level == 1:
        return _awarded(
            "EMPLOYMENT",
            _central_points("6D31", REFORM_RULES_VERSION),
            "The applicant meets the centrally verified Skill Level 1 employment rule.",
            ("6D31",),
            source_url,
        )
    if skill_level == 2:
        return _awarded(
            "EMPLOYMENT",
            _central_points("6D32", REFORM_RULES_VERSION),
            "The applicant meets the centrally verified Skill Level 2 employment rule.",
            ("6D32",),
            source_url,
        )
    return _awarded(
        "EMPLOYMENT",
        0,
        "The reformed points-test work category covers Skill Level 1 and Skill Level 2 occupations only.",
        (),
        source_url,
    )


def _current_education(
    profile: ApplicantProfile,
    source_url: str,
) -> CategoryPoints:
    qualification = profile.qualification
    level = qualification.level
    if level in (EducationLevel.UNKNOWN,):
        return _unknown(
            "EDUCATION",
            "Highest qualification is missing.",
            source_url,
            maximum_points=_central_points("6D71", CURRENT_RULES_VERSION),
        )

    if level is EducationLevel.PHD:
        if qualification.australian is True or qualification.recognised_standard is True:
            return _awarded(
                "EDUCATION",
                _central_points("6D71", CURRENT_RULES_VERSION),
                "Doctoral qualification meets item 6D71.",
                ("6D71",),
                source_url,
            )
        if qualification.australian is False and qualification.recognised_standard is False:
            return _education_alternatives(qualification, source_url)
        return _unknown(
            "EDUCATION",
            "Confirm whether the overseas doctorate is of a recognised standard.",
            source_url,
            maximum_points=_central_points("6D71", CURRENT_RULES_VERSION),
        )

    if level in (EducationLevel.BACHELOR, EducationLevel.HONOURS_MASTERS):
        if qualification.australian is True or qualification.recognised_standard is True:
            return _awarded(
                "EDUCATION",
                _central_points("6D72", CURRENT_RULES_VERSION),
                "At least a recognised bachelor qualification meets item 6D72.",
                ("6D72",),
                source_url,
            )
        if qualification.australian is False and qualification.recognised_standard is False:
            return _education_alternatives(qualification, source_url)
        return _unknown(
            "EDUCATION",
            "Confirm whether the overseas qualification is of a recognised standard.",
            source_url,
            maximum_points=_central_points("6D71", CURRENT_RULES_VERSION),
        )

    if level is EducationLevel.DIPLOMA:
        if qualification.australian is True:
            return _awarded(
                "EDUCATION",
                _central_points("6D73", CURRENT_RULES_VERSION),
                "Australian diploma meets item 6D73.",
                ("6D73",),
                source_url,
            )
        if qualification.australian is None:
            return _unknown(
                "EDUCATION",
                "Confirm whether the diploma was awarded by an Australian institution.",
                source_url,
                maximum_points=_central_points("6D71", CURRENT_RULES_VERSION),
            )
        return _education_alternatives(qualification, source_url)

    if level in (EducationLevel.NONE, EducationLevel.SECONDARY):
        return _education_alternatives(qualification, source_url)

    return _education_alternatives(qualification, source_url)


def _education_alternatives(qualification, source_url: str) -> CategoryPoints:
    if qualification.assessing_authority_suitable is True:
        return _awarded(
            "EDUCATION",
            _central_points("6D75", CURRENT_RULES_VERSION),
            "A qualification or award recognised as suitable by the relevant assessing authority meets item 6D75.",
            ("6D75",),
            source_url,
        )
    if qualification.trade_qualification is True:
        if qualification.australian is True:
            return _awarded(
                "EDUCATION",
                _central_points("6D74", CURRENT_RULES_VERSION),
                "Australian trade qualification meets item 6D74.",
                ("6D74",),
                source_url,
            )
        if qualification.australian is False and qualification.assessing_authority_suitable is False:
            return _awarded("EDUCATION", 0, "No qualifying educational points were established.", (), source_url)
        return _unknown(
            "EDUCATION",
            "Confirm the origin and recognition of the trade qualification.",
            source_url,
            maximum_points=_central_points("6D71", CURRENT_RULES_VERSION),
        )
    if qualification.assessing_authority_suitable is None or qualification.trade_qualification is None:
        return _unknown(
            "EDUCATION",
            "Confirm whether a trade qualification or assessing-authority-recognised qualification applies.",
            source_url,
            maximum_points=_central_points("6D71", CURRENT_RULES_VERSION),
        )
    return _awarded("EDUCATION", 0, "No qualifying educational points were established.", (), source_url)


def _reformed_education(
    profile: ApplicantProfile,
    source_url: str,
) -> CategoryPoints:
    qualification = profile.qualification
    level = qualification.level
    qualification_points: int | None
    qualification_rule = ""
    if level is EducationLevel.PHD and (
        qualification.australian is True or qualification.recognised_standard is True
    ):
        qualification_points = _central_points("6D42", REFORM_RULES_VERSION)
        qualification_rule = "6D42"
    elif level in (EducationLevel.BACHELOR, EducationLevel.HONOURS_MASTERS) and (
        qualification.australian is True or qualification.recognised_standard is True
    ):
        qualification_points = _central_points("6D43", REFORM_RULES_VERSION)
        qualification_rule = "6D43"
    elif level is EducationLevel.DIPLOMA and qualification.australian is True:
        qualification_points = _central_points("6D44", REFORM_RULES_VERSION)
        qualification_rule = "6D44"
    elif qualification.trade_qualification is True and qualification.australian is True:
        qualification_points = _central_points("6D45", REFORM_RULES_VERSION)
        qualification_rule = "6D45"
    elif qualification.assessing_authority_suitable is True:
        qualification_points = _central_points("6D46", REFORM_RULES_VERSION)
        qualification_rule = "6D46"
    elif (
        level in (EducationLevel.PHD, EducationLevel.BACHELOR, EducationLevel.HONOURS_MASTERS)
        and qualification.australian is False
        and qualification.recognised_standard is None
    ):
        return _unknown(
            "EDUCATION",
            "Confirm whether the overseas qualification is of a recognised standard.",
            source_url,
            maximum_points=_central_points("6D41", REFORM_RULES_VERSION),
        )
    elif level is EducationLevel.DIPLOMA and qualification.australian is None:
        return _unknown(
            "EDUCATION",
            "Confirm whether the diploma was awarded by an Australian institution.",
            source_url,
            maximum_points=_central_points("6D41", REFORM_RULES_VERSION),
        )
    else:
        qualification_points = (
            None if level is EducationLevel.UNKNOWN else 0
        )

    if qualification.priority_skills_met is None:
        priority_points = _central_points("6D41", REFORM_RULES_VERSION)
        if qualification_points == priority_points:
            return _awarded(
                "EDUCATION",
                priority_points,
                "A recognised doctorate meets item 6D42; the 50-point priority-skills item cannot increase this category total.",
                (qualification_rule,),
                source_url,
            )
        return CategoryPoints(
            category="EDUCATION",
            points=qualification_points,
            status="UNKNOWN",
            explanation=(
                "Confirmed qualification points are shown as the known subtotal; "
                "confirm whether the applicant meets the Minister's priority-skills requirement."
            ),
            rule_ids=(qualification_rule,) if qualification_rule else (),
            source_url=source_url,
            maximum_points=_central_points("6D41", REFORM_RULES_VERSION),
        )
    if qualification.priority_skills_met:
        priority_points = _central_points("6D41", REFORM_RULES_VERSION)
        return _awarded(
            "EDUCATION",
            max(priority_points, qualification_points or 0),
            "The official priority-skills requirement is reported as met.",
            ("6D41",)
            if qualification_points is None or qualification_points <= priority_points
            else ("6D41", qualification_rule),
            source_url,
        )
    if qualification_points is None:
        return _unknown(
            "EDUCATION",
            "Highest qualification is missing.",
            source_url,
            maximum_points=_central_points("6D41", REFORM_RULES_VERSION),
        )
    if qualification_points:
        return _awarded(
            "EDUCATION",
            qualification_points,
            "Points are based on the highest confirmed reformed education qualification.",
            (qualification_rule,),
            source_url,
        )
    return _awarded("EDUCATION", 0, "No reformed education or priority-skills points were established.", (), source_url)


def _current_partner(profile: ApplicantProfile, source_url: str) -> CategoryPoints:
    maximum_points = _central_points("6D111", CURRENT_RULES_VERSION)
    partner = profile.partner
    if profile.partner_status is PartnerStatus.UNKNOWN:
        return _unknown(
            "PARTNER",
            "Partner circumstances are missing.",
            source_url,
            maximum_points=maximum_points,
        )
    if profile.partner_status is PartnerStatus.SINGLE:
        return _awarded(
            "PARTNER",
            _central_points("6D112", CURRENT_RULES_VERSION),
            "No spouse or de facto partner meets item 6D112.",
            ("6D112",),
            source_url,
        )
    if partner.australian_citizen_or_pr is True:
        return _awarded(
            "PARTNER",
            _central_points("6D112", CURRENT_RULES_VERSION),
            "An Australian citizen or permanent-resident partner meets item 6D112.",
            ("6D112",),
            source_url,
        )
    if partner.australian_citizen_or_pr is None:
        return _unknown(
            "PARTNER",
            "Confirm whether the partner is an Australian citizen or permanent resident.",
            source_url,
            maximum_points=maximum_points,
        )

    if partner.competent_english is None:
        return _unknown(
            "PARTNER",
            "Partner competent English status is missing.",
            source_url,
            maximum_points=maximum_points,
        )
    if partner.competent_english is False:
        return _awarded("PARTNER", 0, "The partner does not meet the competent-English partner category.", (), source_url)
    if partner.same_subclass_applicant is None:
        return _unknown(
            "PARTNER",
            "Confirm that both partners are applicants for the same subclass.",
            source_url,
            maximum_points=maximum_points,
        )
    if partner.same_subclass_applicant is False:
        return _awarded("PARTNER", 0, "The partner is not an applicant for the same subclass.", (), source_url)
    if partner.skilled is True:
        if partner.age is None:
            return _unknown(
                "PARTNER",
                "Partner age is needed to assess the under-45 skilled-partner condition.",
                source_url,
                maximum_points=maximum_points,
            )
        if partner.age < 45:
            return _awarded(
                "PARTNER",
                _central_points("6D111", CURRENT_RULES_VERSION),
                "The under-45 partner has suitable assessed skills and competent English.",
                ("6D111",),
                source_url,
            )
    elif partner.skilled is None:
        return _unknown(
            "PARTNER",
            "Confirm whether the partner has a suitable skills assessment in a nominated occupation.",
            source_url,
            maximum_points=maximum_points,
        )
    return _awarded(
        "PARTNER",
        _central_points("6D113", CURRENT_RULES_VERSION),
        "The partner has competent English and meets item 6D113.",
        ("6D113",),
        source_url,
    )


def _reformed_partner(profile: ApplicantProfile, source_url: str) -> CategoryPoints:
    partner = profile.partner
    maximum_points = _central_points("6D81", REFORM_RULES_VERSION)
    if profile.partner_status is PartnerStatus.UNKNOWN:
        return _unknown(
            "PARTNER",
            "Partner circumstances are missing.",
            source_url,
            maximum_points=maximum_points,
        )
    if profile.partner_status is PartnerStatus.SINGLE:
        return _awarded(
            "PARTNER",
            maximum_points,
            "No spouse or de facto partner meets item 6D81.",
            ("6D81",),
            source_url,
        )
    if partner.australian_citizen_or_pr is True:
        return _awarded(
            "PARTNER",
            maximum_points,
            "An Australian citizen or permanent-resident partner meets item 6D81.",
            ("6D81",),
            source_url,
        )
    if partner.australian_citizen_or_pr is None:
        return _unknown(
            "PARTNER",
            "Confirm whether the partner is an Australian citizen or permanent resident.",
            source_url,
            maximum_points=maximum_points,
        )
    if partner.same_subclass_applicant is None or partner.age is None:
        return _unknown(
            "PARTNER",
            "Partner age and same-subclass applicant status are required by the reformed rules.",
            source_url,
            maximum_points=maximum_points,
        )
    if partner.same_subclass_applicant is False or partner.age >= 45:
        return _awarded("PARTNER", 0, "The partner does not meet the reformed age and same-application conditions.", (), source_url)

    level = partner.qualification
    recognized = partner.recognised_standard
    education_points = 0
    education_rule = ""
    education_unknown = (
        level is EducationLevel.UNKNOWN
        or (
            level in (
                EducationLevel.PHD,
                EducationLevel.BACHELOR,
                EducationLevel.HONOURS_MASTERS,
            )
            and (
                (
                    recognized is None
                    and partner.qualification_australian is not True
                )
                or (
                    partner.qualification_australian is None
                    and recognized is not True
                )
            )
        )
    )
    if not education_unknown and level is EducationLevel.PHD and (
        recognized is True or partner.qualification_australian is True
    ):
        education_points, education_rule = (
            _central_points("6D82", REFORM_RULES_VERSION),
            "6D82",
        )
    elif not education_unknown and level in (
        EducationLevel.BACHELOR,
        EducationLevel.HONOURS_MASTERS,
    ) and (recognized is True or partner.qualification_australian is True):
        education_points, education_rule = (
            _central_points("6D85", REFORM_RULES_VERSION),
            "6D85",
        )
    english_rule = {
        EnglishProficiency.SUPERIOR: (
            _central_points("6D88", REFORM_RULES_VERSION),
            "6D88",
        ),
        EnglishProficiency.PROFICIENT: (
            _central_points("6D89", REFORM_RULES_VERSION),
            "6D89",
        ),
    }.get(partner.english_proficiency, (0, ""))
    english_unknown = partner.english_proficiency is EnglishProficiency.UNKNOWN
    if education_unknown:
        if english_unknown:
            known_points = 0
            known_rule = ""
        else:
            known_points, known_rule = english_rule
        maximum_with_education = {
            EnglishProficiency.SUPERIOR: _central_points(
                "6D83", REFORM_RULES_VERSION
            ),
            EnglishProficiency.PROFICIENT: _central_points(
                "6D84", REFORM_RULES_VERSION
            ),
        }.get(
            partner.english_proficiency,
            _central_points("6D82", REFORM_RULES_VERSION),
        )
        return CategoryPoints(
            category="PARTNER",
            points=known_points,
            status="UNKNOWN",
            explanation=(
                "Partner education is unresolved; the displayed points are the "
                "known English-only subtotal."
            ),
            rule_ids=(known_rule,) if known_rule else (),
            source_url=source_url,
            maximum_points=(
                maximum_points
                if english_unknown
                else maximum_with_education
            ),
        )
    if english_unknown:
        maximum_with_english = (
            _central_points("6D83", REFORM_RULES_VERSION)
            if education_rule == "6D82"
            else _central_points("6D86", REFORM_RULES_VERSION)
            if education_rule == "6D85"
            else _central_points("6D88", REFORM_RULES_VERSION)
        )
        return CategoryPoints(
            category="PARTNER",
            points=education_points,
            status="UNKNOWN",
            explanation=(
                "Partner education points are known; English proficiency is "
                "needed to complete this category."
            ),
            rule_ids=(education_rule,) if education_rule else (),
            source_url=source_url,
            maximum_points=maximum_with_english,
        )
    if education_points:
        if partner.english_proficiency is EnglishProficiency.SUPERIOR:
            points, rule = (
                (
                    _central_points("6D83", REFORM_RULES_VERSION),
                    "6D83",
                )
                if education_rule == "6D82"
                else (
                    _central_points("6D86", REFORM_RULES_VERSION),
                    "6D86",
                )
            )
        elif partner.english_proficiency is EnglishProficiency.PROFICIENT:
            points, rule = (
                (
                    _central_points("6D84", REFORM_RULES_VERSION),
                    "6D84",
                )
                if education_rule == "6D82"
                else (
                    _central_points("6D87", REFORM_RULES_VERSION),
                    "6D87",
                )
            )
        else:
            points, rule = education_points, education_rule
        return _awarded("PARTNER", points, "Points reflect the partner's highest applicable reformed qualification.", (rule,), source_url)
    if english_rule[0]:
        return _awarded(
            "PARTNER",
            english_rule[0],
            "The partner meets the reformed English-only partner qualification.",
            (english_rule[1],),
            source_url,
        )
    return _awarded("PARTNER", 0, "No reformed partner qualification points were established.", (), source_url)


def _current_nomination(
    profile: ApplicantProfile,
    subclass: str,
    source_url: str,
) -> CategoryPoints:
    if subclass == "189":
        return _not_applicable("NOMINATION", "Subclass 189 has no nomination points category.", source_url)
    if subclass == "190":
        if profile.nomination_confirmed is None:
            return _unknown(
                "NOMINATION",
                "Confirm whether the Subclass 190 nomination is in effect.",
                source_url,
                maximum_points=_central_points("6D121", CURRENT_RULES_VERSION),
            )
        return _awarded(
            "NOMINATION",
            (
                _central_points("6D121", CURRENT_RULES_VERSION)
                if profile.nomination_confirmed
                else 0
            ),
            "A current State or Territory nomination meets item 6D121.",
            ("6D121",) if profile.nomination_confirmed else (),
            source_url,
        )
    if profile.regional_sponsorship_accepted is None:
        return _unknown(
            "NOMINATION",
            "Confirm whether the Subclass 491 nomination or family sponsorship is accepted.",
            source_url,
            maximum_points=_central_points("6D131", CURRENT_RULES_VERSION),
        )
    return _awarded(
        "NOMINATION",
        (
            _central_points("6D131", CURRENT_RULES_VERSION)
            if profile.regional_sponsorship_accepted
            else 0
        ),
        "An accepted Subclass 491 nomination or family sponsorship meets item 6D131.",
        ("6D131",) if profile.regional_sponsorship_accepted else (),
        source_url,
    )


def _reformed_nomination(
    profile: ApplicantProfile,
    subclass: str,
    source_url: str,
) -> CategoryPoints:
    version = REFORM_RULES_VERSION
    if subclass == "189":
        return _not_applicable("NOMINATION", "Subclass 189 has no nomination points category.", source_url)
    is_491 = subclass == "491"
    maximum_points = max(
        _nomination_rule(version, subclass, group).points_value or 0
        for group in range(1, 6)
    )
    confirmed = (
        profile.regional_sponsorship_accepted
        if is_491
        else profile.nomination_confirmed
    )
    group = (
        profile.regional_sponsorship_group
        if is_491
        else profile.nomination_group
    )
    if confirmed is None:
        return _unknown(
            "NOMINATION",
            "Confirm whether the nomination or sponsorship is accepted.",
            source_url,
            maximum_points=maximum_points,
        )
    if confirmed is False:
        return _awarded("NOMINATION", 0, "No accepted nomination or sponsorship was reported.", (), source_url)
    if group is None:
        return _unknown(
            "NOMINATION",
            "The reformed rules require the official State or Territory group number.",
            source_url,
            maximum_points=maximum_points,
        )
    rule = _nomination_rule(version, subclass, group)
    return _awarded(
        "NOMINATION",
        rule.points_value or 0,
        f"The accepted nomination or sponsorship is reported as belonging to Group {group}.",
        (rule.rule_id,),
        source_url,
    )


def _regional_study(
    profile: ApplicantProfile,
    subclass: str,
    source_url: str,
    *,
    is_reform: bool,
) -> CategoryPoints:
    if subclass == "189" and is_reform:
        return _not_applicable("REGIONAL_STUDY", "Regional study points apply only to Subclass 190 and 491.", source_url)
    australian_study_requirement = profile.qualification.australian_study_requirement
    regional_study = profile.qualification.regional_study
    if regional_study is False:
        return _awarded(
            "REGIONAL_STUDY",
            0,
            "The applicant did not meet the regional study qualification.",
            (),
            source_url,
        )
    if australian_study_requirement is False:
        return _awarded(
            "REGIONAL_STUDY",
            0,
            "The Australian study requirement was not met, so regional study points do not apply.",
            (),
            source_url,
        )
    if australian_study_requirement is None or regional_study is None:
        return _unknown(
            "REGIONAL_STUDY",
            "Confirm the Australian study requirement and the regional campus/residence conditions.",
            source_url,
            maximum_points=_central_points(
                "6D71" if is_reform else "6D101",
                REFORM_RULES_VERSION if is_reform else CURRENT_RULES_VERSION,
            ),
        )
    return _boolean_category(
        "REGIONAL_STUDY",
        regional_study,
        "6D71" if is_reform else "6D101",
        source_url,
        REFORM_RULES_VERSION if is_reform else CURRENT_RULES_VERSION,
    )


def _tier_points(
    years: float,
    tiers: tuple[tuple[int, int, str], ...],
) -> tuple[int, str]:
    for minimum_years, points, rule_id in tiers:
        if years >= minimum_years:
            return points, rule_id
    return 0, ""


def _boolean_category(
    category: str,
    applies: bool | None,
    rule_id: str,
    source_url: str,
    rules_version: str,
) -> CategoryPoints:
    points = _central_points(rule_id, rules_version)
    if applies is None:
        return _unknown(
            category,
            "This qualification has not been confirmed.",
            source_url,
            maximum_points=points,
        )
    if applies:
        return _awarded(category, points, f"Confirmed qualification meets item {rule_id}.", (rule_id,), source_url)
    return _awarded(category, 0, "This qualification was reported as not met.", (), source_url)


def _awarded(
    category: str,
    points: int,
    explanation: str,
    rule_ids: tuple[str, ...],
    source_url: str,
) -> CategoryPoints:
    return CategoryPoints(
        category=category,
        points=points,
        status="AWARDED" if points else "NOT_AWARDED",
        explanation=explanation,
        rule_ids=rule_ids,
        source_url=source_url,
        maximum_points=points,
    )


def _unknown(
    category: str,
    explanation: str,
    source_url: str,
    *,
    maximum_points: int = 0,
) -> CategoryPoints:
    return CategoryPoints(
        category=category,
        points=None,
        status="UNKNOWN",
        explanation=explanation,
        rule_ids=(),
        source_url=source_url,
        maximum_points=maximum_points,
    )


def _not_applicable(
    category: str,
    explanation: str,
    source_url: str,
) -> CategoryPoints:
    return CategoryPoints(
        category=category,
        points=0,
        status="NOT_APPLICABLE",
        explanation=explanation,
        rule_ids=(),
        source_url=source_url,
        maximum_points=0,
    )
