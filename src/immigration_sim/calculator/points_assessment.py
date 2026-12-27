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
from ..rules.models import RulesValidationError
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
        ),
        CategoryPoints(
            category="ENGLISH",
            points=english.points,
            status=english.status,
            explanation=english.explanation,
            rule_ids=(english.rule_id,) if english.rule_id else (),
            source_url=english.source_url,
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
                    10,
                    "6D7A1",
                    source_url,
                ),
                _boolean_category(
                    "AUSTRALIAN_STUDY",
                    profile.qualification.australian_study_requirement,
                    5,
                    "6D81",
                    source_url,
                ),
                _boolean_category(
                    "PROFESSIONAL_YEAR",
                    profile.qualification.professional_year,
                    5,
                    "6D61",
                    source_url,
                ),
                _boolean_category(
                    "COMMUNITY_LANGUAGE",
                    profile.qualification.credentialled_community_language,
                    5,
                    "6D91",
                    source_url,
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
                    5,
                    "6D51",
                    source_url,
                ),
                _boolean_category(
                    "COMMUNITY_LANGUAGE",
                    profile.qualification.credentialled_community_language,
                    5,
                    "6D61",
                    source_url,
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


def _current_employment(
    profile: ApplicantProfile,
    source_url: str,
) -> CategoryPoints:
    overseas = profile.employment.overseas_years
    australian = profile.employment.australian_years
    if overseas is None or australian is None:
        return _unknown(
            "EMPLOYMENT",
            "Enter qualifying skilled employment years in the previous 10 years for both overseas and Australian work.",
            source_url,
        )

    overseas_points, overseas_rule = _tier_points(
        overseas, ((8, 15, "6D33"), (5, 10, "6D32"), (3, 5, "6D31"))
    )
    australian_points, australian_rule = _tier_points(
        australian,
        ((8, 20, "6D44"), (5, 15, "6D43"), (3, 10, "6D42"), (1, 5, "6D41")),
    )
    combined = overseas_points + australian_points
    rules = tuple(rule for rule in (overseas_rule, australian_rule) if rule)
    if combined > 20:
        return _awarded(
            "EMPLOYMENT",
            20,
            "Overseas and Australian employment points are combined and capped at 20.",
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
    if years is None or australian is None:
        return _unknown(
            "EMPLOYMENT",
            "Enter qualifying skilled employment years in the previous 10 years for both overseas and Australian work.",
            source_url,
        )
    total_years = years + australian
    if total_years < 2:
        return _awarded(
            "EMPLOYMENT",
            0,
            "Fewer than 24 months of qualifying employment were entered.",
            (),
            source_url,
        )
    skill_level = profile.occupation_skill_level
    if skill_level is None:
        return _unknown(
            "EMPLOYMENT",
            "The reformed work category needs the nominated occupation's ANZSCO skill level.",
            source_url,
        )
    if skill_level == 1:
        return _awarded(
            "EMPLOYMENT",
            20,
            "At least 24 months of eligible Skill Level 1 employment yields 20 points.",
            ("6D31",),
            source_url,
        )
    if skill_level == 2:
        return _awarded(
            "EMPLOYMENT",
            10,
            "At least 24 months of eligible Skill Level 2 employment yields 10 points.",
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
        return _unknown("EDUCATION", "Highest qualification is missing.", source_url)

    if level is EducationLevel.PHD:
        if qualification.australian is True or qualification.recognised_standard is True:
            return _awarded("EDUCATION", 20, "Doctoral qualification meets item 6D71.", ("6D71",), source_url)
        if qualification.australian is False and qualification.recognised_standard is False:
            return _education_alternatives(qualification, source_url)
        return _unknown(
            "EDUCATION",
            "Confirm whether the overseas doctorate is of a recognised standard.",
            source_url,
        )

    if level in (EducationLevel.BACHELOR, EducationLevel.HONOURS_MASTERS):
        if qualification.australian is True or qualification.recognised_standard is True:
            return _awarded(
                "EDUCATION", 15, "At least a recognised bachelor qualification meets item 6D72.", ("6D72",), source_url
            )
        if qualification.australian is False and qualification.recognised_standard is False:
            return _education_alternatives(qualification, source_url)
        return _unknown(
            "EDUCATION",
            "Confirm whether the overseas qualification is of a recognised standard.",
            source_url,
        )

    if level is EducationLevel.DIPLOMA:
        if qualification.australian is True:
            return _awarded("EDUCATION", 10, "Australian diploma meets item 6D73.", ("6D73",), source_url)
        if qualification.australian is None:
            return _unknown("EDUCATION", "Confirm whether the diploma was awarded by an Australian institution.", source_url)
        return _education_alternatives(qualification, source_url)

    if level in (EducationLevel.NONE, EducationLevel.SECONDARY):
        return _education_alternatives(qualification, source_url)

    return _education_alternatives(qualification, source_url)


def _education_alternatives(qualification, source_url: str) -> CategoryPoints:
    if qualification.assessing_authority_suitable is True:
        return _awarded(
            "EDUCATION",
            10,
            "A qualification or award recognised as suitable by the relevant assessing authority meets item 6D75.",
            ("6D75",),
            source_url,
        )
    if qualification.trade_qualification is True:
        if qualification.australian is True:
            return _awarded("EDUCATION", 10, "Australian trade qualification meets item 6D74.", ("6D74",), source_url)
        if qualification.australian is False and qualification.assessing_authority_suitable is False:
            return _awarded("EDUCATION", 0, "No qualifying educational points were established.", (), source_url)
        return _unknown("EDUCATION", "Confirm the origin and recognition of the trade qualification.", source_url)
    if qualification.assessing_authority_suitable is None or qualification.trade_qualification is None:
        return _unknown(
            "EDUCATION",
            "Confirm whether a trade qualification or assessing-authority-recognised qualification applies.",
            source_url,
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
        qualification_points = 50
        qualification_rule = "6D42"
    elif level in (EducationLevel.BACHELOR, EducationLevel.HONOURS_MASTERS) and (
        qualification.australian is True or qualification.recognised_standard is True
    ):
        qualification_points = 20
        qualification_rule = "6D43"
    elif level is EducationLevel.DIPLOMA and qualification.australian is True:
        qualification_points = 10
        qualification_rule = "6D44"
    elif qualification.trade_qualification is True and qualification.australian is True:
        qualification_points = 10
        qualification_rule = "6D45"
    elif qualification.assessing_authority_suitable is True:
        qualification_points = 10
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
        )
    elif level is EducationLevel.DIPLOMA and qualification.australian is None:
        return _unknown("EDUCATION", "Confirm whether the diploma was awarded by an Australian institution.", source_url)
    else:
        qualification_points = (
            None if level is EducationLevel.UNKNOWN else 0
        )

    if qualification.priority_skills_met is None:
        if qualification_points == 50:
            return _awarded(
                "EDUCATION",
                50,
                "A recognised doctorate meets item 6D42; the 50-point priority-skills item cannot increase this category total.",
                (qualification_rule,),
                source_url,
            )
        return _unknown(
            "EDUCATION",
            "Confirm whether the applicant meets the Minister's priority-skills requirement.",
            source_url,
        )
    if qualification.priority_skills_met:
        return _awarded(
            "EDUCATION",
            max(50, qualification_points or 0),
            "The official priority-skills requirement is reported as met.",
            ("6D41",)
            if qualification_points is None or qualification_points <= 50
            else ("6D41", qualification_rule),
            source_url,
        )
    if qualification_points is None:
        return _unknown("EDUCATION", "Highest qualification is missing.", source_url)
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
    partner = profile.partner
    if profile.partner_status is PartnerStatus.UNKNOWN:
        return _unknown("PARTNER", "Partner circumstances are missing.", source_url)
    if profile.partner_status is PartnerStatus.SINGLE:
        return _awarded("PARTNER", 10, "No spouse or de facto partner meets item 6D112.", ("6D112",), source_url)
    if partner.australian_citizen_or_pr is True:
        return _awarded("PARTNER", 10, "An Australian citizen or permanent-resident partner meets item 6D112.", ("6D112",), source_url)
    if partner.australian_citizen_or_pr is None:
        return _unknown("PARTNER", "Confirm whether the partner is an Australian citizen or permanent resident.", source_url)

    if partner.competent_english is None:
        return _unknown("PARTNER", "Partner competent English status is missing.", source_url)
    if partner.competent_english is False:
        return _awarded("PARTNER", 0, "The partner does not meet the competent-English partner category.", (), source_url)
    if partner.same_subclass_applicant is None:
        return _unknown("PARTNER", "Confirm that both partners are applicants for the same subclass.", source_url)
    if partner.same_subclass_applicant is False:
        return _awarded("PARTNER", 0, "The partner is not an applicant for the same subclass.", (), source_url)
    if partner.skilled is True:
        if partner.age is None:
            return _unknown("PARTNER", "Partner age is needed to assess the under-45 skilled-partner condition.", source_url)
        if partner.age < 45:
            return _awarded("PARTNER", 10, "The under-45 partner has suitable assessed skills and competent English.", ("6D111",), source_url)
    elif partner.skilled is None:
        return _unknown("PARTNER", "Confirm whether the partner has a suitable skills assessment in a nominated occupation.", source_url)
    return _awarded("PARTNER", 5, "The partner has competent English and meets item 6D113.", ("6D113",), source_url)


def _reformed_partner(profile: ApplicantProfile, source_url: str) -> CategoryPoints:
    partner = profile.partner
    if profile.partner_status is PartnerStatus.UNKNOWN:
        return _unknown("PARTNER", "Partner circumstances are missing.", source_url)
    if profile.partner_status is PartnerStatus.SINGLE:
        return _awarded("PARTNER", 20, "No spouse or de facto partner meets item 6D81.", ("6D81",), source_url)
    if partner.australian_citizen_or_pr is True:
        return _awarded("PARTNER", 20, "An Australian citizen or permanent-resident partner meets item 6D81.", ("6D81",), source_url)
    if partner.australian_citizen_or_pr is None:
        return _unknown("PARTNER", "Confirm whether the partner is an Australian citizen or permanent resident.", source_url)
    if partner.same_subclass_applicant is None or partner.age is None:
        return _unknown("PARTNER", "Partner age and same-subclass applicant status are required by the reformed rules.", source_url)
    if partner.same_subclass_applicant is False or partner.age >= 45:
        return _awarded("PARTNER", 0, "The partner does not meet the reformed age and same-application conditions.", (), source_url)

    level = partner.qualification
    recognized = partner.recognised_standard
    education_points = 0
    education_rule = ""
    if level is EducationLevel.PHD and (
        recognized is True or partner.qualification_australian is True
    ):
        education_points, education_rule = 10, "6D82"
    elif level in (
        EducationLevel.BACHELOR,
        EducationLevel.HONOURS_MASTERS,
    ) and (recognized is True or partner.qualification_australian is True):
        education_points, education_rule = 5, "6D85"
    elif level in (
        EducationLevel.PHD,
        EducationLevel.BACHELOR,
        EducationLevel.HONOURS_MASTERS,
    ) and recognized is None and partner.qualification_australian is None:
        return _unknown("PARTNER", "Confirm whether the partner's overseas qualification is of a recognised standard.", source_url)

    english_points = {
        EnglishProficiency.SUPERIOR: (10, "6D88"),
        EnglishProficiency.PROFICIENT: (5, "6D89"),
    }.get(partner.english_proficiency, (0, ""))
    if education_points:
        if partner.english_proficiency is EnglishProficiency.SUPERIOR:
            points, rule = (20, "6D83") if education_points == 10 else (15, "6D86")
        elif partner.english_proficiency is EnglishProficiency.PROFICIENT:
            points, rule = (15, "6D84") if education_points == 10 else (10, "6D87")
        elif partner.english_proficiency is EnglishProficiency.UNKNOWN:
            return _unknown("PARTNER", "Partner English proficiency is needed to determine the highest applicable partner category.", source_url)
        else:
            points, rule = education_points, education_rule
        return _awarded("PARTNER", points, "Points reflect the partner's highest applicable reformed qualification.", (rule,), source_url)
    if partner.english_proficiency is EnglishProficiency.UNKNOWN:
        return _unknown("PARTNER", "Partner English proficiency is needed to assess the reformed partner points.", source_url)
    if english_points[0]:
        return _awarded(
            "PARTNER",
            english_points[0],
            "The partner meets the reformed English-only partner qualification.",
            (english_points[1],),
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
            return _unknown("NOMINATION", "Confirm whether the Subclass 190 nomination is in effect.", source_url)
        return _awarded(
            "NOMINATION",
            5 if profile.nomination_confirmed else 0,
            "A current State or Territory nomination for Subclass 190 yields 5 points.",
            ("6D121",) if profile.nomination_confirmed else (),
            source_url,
        )
    if profile.regional_sponsorship_accepted is None:
        return _unknown("NOMINATION", "Confirm whether the Subclass 491 nomination or family sponsorship is accepted.", source_url)
    return _awarded(
        "NOMINATION",
        15 if profile.regional_sponsorship_accepted else 0,
        "An accepted Subclass 491 nomination or family sponsorship yields 15 points.",
        ("6D131",) if profile.regional_sponsorship_accepted else (),
        source_url,
    )


def _reformed_nomination(
    profile: ApplicantProfile,
    subclass: str,
    source_url: str,
) -> CategoryPoints:
    if subclass == "189":
        return _not_applicable("NOMINATION", "Subclass 189 has no nomination points category.", source_url)
    is_491 = subclass == "491"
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
        return _unknown("NOMINATION", "Confirm whether the nomination or sponsorship is accepted.", source_url)
    if confirmed is False:
        return _awarded("NOMINATION", 0, "No accepted nomination or sponsorship was reported.", (), source_url)
    if group is None:
        return _unknown("NOMINATION", "The reformed rules require the official State or Territory group number.", source_url)
    rule_id = f"6D{100 + group}" if is_491 else f"6D9{group}"
    return _awarded(
        "NOMINATION",
        group * 5,
        f"The accepted nomination or sponsorship is reported as belonging to Group {group}.",
        (rule_id,),
        source_url,
    )


def _regional_study(
    profile: ApplicantProfile,
    subclass: str,
    source_url: str,
    *,
    is_reform: bool,
) -> CategoryPoints:
    if subclass == "189":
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
        )
    return _boolean_category(
        "REGIONAL_STUDY",
        regional_study,
        5,
        "6D71" if is_reform else "6D101",
        source_url,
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
    points: int,
    rule_id: str,
    source_url: str,
) -> CategoryPoints:
    if applies is None:
        return _unknown(category, "This qualification has not been confirmed.", source_url)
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
    )


def _unknown(category: str, explanation: str, source_url: str) -> CategoryPoints:
    return CategoryPoints(
        category=category,
        points=None,
        status="UNKNOWN",
        explanation=explanation,
        rule_ids=(),
        source_url=source_url,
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
    )
