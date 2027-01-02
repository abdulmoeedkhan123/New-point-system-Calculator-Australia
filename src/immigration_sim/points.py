"""UI-facing adapter for the centralized, versioned points calculator."""

from dataclasses import dataclass
from datetime import date
from enum import Enum

from .calculator.points_assessment import (
    CategoryPoints,
    calculate_points_assessment,
)
from .models.applicant import (
    ApplicantProfile as CoreApplicantProfile,
    EducationLevel,
    EnglishProficiency,
    EnglishTestResult,
    EmploymentHistory,
    PartnerProfile,
    PartnerStatus,
    Qualification as CoreQualification,
)
from .rules.age_rules import (
    CURRENT_RULES_VERSION,
    CURRENT_SOURCE_URL,
    REFORM_APPLICATION_DATE,
    REFORM_RULES_VERSION,
    REFORM_SOURCE_URL,
)
from .rules.schedule6d_rules import CURRENT_MINIMUM_POINTS_THRESHOLD


MINIMUM_POINTS_THRESHOLD = CURRENT_MINIMUM_POINTS_THRESHOLD
RULES_VERSION = CURRENT_RULES_VERSION
RULES_SOURCE = CURRENT_SOURCE_URL
FUTURE_RULES_VERSION = REFORM_RULES_VERSION
FUTURE_RULES_SOURCE = REFORM_SOURCE_URL
FUTURE_ANNOUNCEMENT_SOURCE = (
    "https://www.homeaffairs.gov.au/news-subsite/Pages/2026-Dec/"
    "new-skilled-visa-points-test-what-you-need-to-know.aspx"
)
_CURRENT_APPLICATION_DATE = date(2027, 6, 30)


class VisaSubclass(str, Enum):
    SUBCLASS_189 = "189"
    SUBCLASS_190 = "190"
    SUBCLASS_491 = "491"


class RulesetMode(str, Enum):
    CURRENT = "Current system (applications before 1 July 2027)"
    FUTURE_2027 = "2027 system (applications from 1 July 2027)"
    COMPARE = "Compare current and 2027 systems"
    COMPARE_PATHWAYS = "Compare subclasses 189, 190, and 491"


class Answer(str, Enum):
    YES = "Yes"
    NO = "No"
    UNKNOWN = "Not sure"


class EnglishLevel(str, Enum):
    BELOW_COMPETENT = "Below competent / no qualifying result"
    COMPETENT = "Competent"
    PROFICIENT = "Proficient"
    SUPERIOR = "Superior"
    UNKNOWN = "Not sure"


class Qualification(str, Enum):
    NONE = "No qualifying qualification"
    TRADE_OR_DIPLOMA = "Australian trade qualification or diploma"
    BACHELOR = "Bachelor degree or recognised bachelor qualification"
    DOCTORATE = "Doctorate"
    ASSESSING_AUTHORITY = "Qualification recognised by assessing authority as suitable"
    UNKNOWN = "Not sure"


class PartnerQualification(str, Enum):
    NO_PARTNER_OR_AUSTRALIAN_PARTNER = (
        "No partner, or partner is an Australian citizen/permanent resident"
    )
    SKILLED_PARTNER = "Partner meets skilled-partner requirements"
    COMPETENT_ENGLISH_PARTNER = "Partner has competent English only"
    NO_QUALIFYING_PARTNER_POINTS = "No qualifying partner points"
    UNKNOWN = "Not sure"


class OccupationSkillLevel(str, Enum):
    LEVEL_1 = "ANZSCO Skill Level 1"
    LEVEL_2 = "ANZSCO Skill Level 2"
    LEVEL_3_TO_5 = "ANZSCO Skill Level 3–5"
    UNKNOWN = "Not sure"


class FuturePartnerStatus(str, Enum):
    NO_PARTNER_OR_AUSTRALIAN_PARTNER = (
        "No partner, or partner is an Australian citizen/permanent resident"
    )
    ELIGIBLE_PARTNER = "Partner meets 2027 partner eligibility conditions"
    NOT_ELIGIBLE = "Partner does not meet 2027 partner conditions"
    UNKNOWN = "Not sure"


class FuturePartnerEducation(str, Enum):
    NONE = "No qualifying degree"
    BACHELOR = "Bachelor degree or higher"
    DOCTORATE = "Doctorate"
    UNKNOWN = "Not sure"


class FutureStateGroup(str, Enum):
    GROUP_1 = "Group 1"
    GROUP_2 = "Group 2"
    GROUP_3 = "Group 3"
    GROUP_4 = "Group 4"
    GROUP_5 = "Group 5"
    UNKNOWN = "Not sure / not published"


@dataclass(frozen=True)
class ApplicantProfile:
    """Applicant details accepted by the Streamlit assessment form."""

    subclass: VisaSubclass
    age_at_invitation: int | None
    english_level: EnglishLevel
    overseas_skilled_months: int | None
    australian_skilled_months: int | None
    qualification: Qualification
    specialist_education: Answer
    australian_study: Answer
    professional_year: Answer
    credentialled_community_language: Answer
    regional_study: Answer
    partner_qualification: PartnerQualification
    state_nomination: Answer
    accepted_family_sponsorship: Answer
    future_skilled_months: int | None = None
    occupation_skill_level: OccupationSkillLevel = OccupationSkillLevel.UNKNOWN
    priority_skills: Answer = Answer.UNKNOWN
    future_partner_status: FuturePartnerStatus = FuturePartnerStatus.UNKNOWN
    future_partner_education: FuturePartnerEducation = FuturePartnerEducation.UNKNOWN
    future_partner_english: EnglishLevel = EnglishLevel.UNKNOWN
    future_state_group: FutureStateGroup = FutureStateGroup.UNKNOWN
    anzsco_code: str | None = None


@dataclass(frozen=True)
class PointsLine:
    """Compatibility view of one centrally evaluated points category."""

    rule_id: str
    category: str
    points: int
    maximum_points: int
    explanation: str
    unresolved: bool = False
    provisional: bool = False


@dataclass(frozen=True)
class PointsAssessment:
    """UI assessment containing known points and centrally derived upper bounds."""

    subclass: VisaSubclass
    total_points: int
    maximum_possible_points: int
    breakdown: tuple[PointsLine, ...]
    unresolved_categories: tuple[str, ...]
    rules_version: str = CURRENT_RULES_VERSION


@dataclass(frozen=True)
class PointsComparisonRow:
    """One category's current and future points range and change range."""

    category: str
    current_minimum: int
    current_maximum: int
    future_minimum: int
    future_maximum: int
    change_minimum: int
    change_maximum: int


def _validate_months(profile: ApplicantProfile, *, future: bool) -> None:
    values = (
        (("Future", profile.future_skilled_months),)
        if future
        else (
            ("Overseas", profile.overseas_skilled_months),
            ("Australian", profile.australian_skilled_months),
        )
    )
    for label, months in values:
        if months is not None and not 0 <= months <= 120:
            raise ValueError(f"{label} skilled employment months must be between 0 and 120.")
    if profile.age_at_invitation is not None and not 0 <= profile.age_at_invitation <= 120:
        raise ValueError("Age at invitation must be between 0 and 120.")


def _answer_value(answer: Answer) -> bool | None:
    return {
        Answer.YES: True,
        Answer.NO: False,
        Answer.UNKNOWN: None,
    }[answer]


def _english_proficiency(level: EnglishLevel) -> EnglishProficiency:
    return {
        EnglishLevel.BELOW_COMPETENT: EnglishProficiency.BELOW_COMPETENT,
        EnglishLevel.COMPETENT: EnglishProficiency.COMPETENT,
        EnglishLevel.PROFICIENT: EnglishProficiency.PROFICIENT,
        EnglishLevel.SUPERIOR: EnglishProficiency.SUPERIOR,
        EnglishLevel.UNKNOWN: EnglishProficiency.UNKNOWN,
    }[level]


def _qualification(profile: ApplicantProfile) -> tuple[EducationLevel, CoreQualification]:
    level = {
        Qualification.NONE: EducationLevel.NONE,
        Qualification.TRADE_OR_DIPLOMA: EducationLevel.DIPLOMA,
        Qualification.BACHELOR: EducationLevel.BACHELOR,
        Qualification.DOCTORATE: EducationLevel.PHD,
        Qualification.ASSESSING_AUTHORITY: EducationLevel.NONE,
        Qualification.UNKNOWN: EducationLevel.UNKNOWN,
    }[profile.qualification]
    recognized = (
        True
        if profile.qualification in (Qualification.BACHELOR, Qualification.DOCTORATE)
        else False
        if profile.qualification
        in (Qualification.NONE, Qualification.TRADE_OR_DIPLOMA, Qualification.ASSESSING_AUTHORITY)
        else None
    )
    qualification = CoreQualification(
        level=level,
        australian=(
            True
            if profile.qualification is Qualification.TRADE_OR_DIPLOMA
            else None
        ),
        recognised_standard=recognized,
        trade_qualification=(
            False if profile.qualification is not Qualification.UNKNOWN else None
        ),
        assessing_authority_suitable=(
            True
            if profile.qualification is Qualification.ASSESSING_AUTHORITY
            else False
            if profile.qualification is not Qualification.UNKNOWN
            else None
        ),
        specialist_education=_answer_value(profile.specialist_education),
        australian_study_requirement=_answer_value(profile.australian_study),
        professional_year=_answer_value(profile.professional_year),
        credentialled_community_language=_answer_value(
            profile.credentialled_community_language
        ),
        regional_study=_answer_value(profile.regional_study),
        priority_skills_met=_answer_value(profile.priority_skills),
    )
    return level, qualification


def _current_partner(profile: ApplicantProfile) -> tuple[PartnerStatus, PartnerProfile]:
    category = profile.partner_qualification
    if category is PartnerQualification.NO_PARTNER_OR_AUSTRALIAN_PARTNER:
        return PartnerStatus.SINGLE, PartnerProfile(status=PartnerStatus.SINGLE)
    if category is PartnerQualification.UNKNOWN:
        return PartnerStatus.UNKNOWN, PartnerProfile()
    skilled = category is PartnerQualification.SKILLED_PARTNER
    competent = category in (
        PartnerQualification.SKILLED_PARTNER,
        PartnerQualification.COMPETENT_ENGLISH_PARTNER,
    )
    status = (
        PartnerStatus.PARTNER_POINTS_ELIGIBLE
        if competent
        else PartnerStatus.PARTNER_NOT_POINTS_ELIGIBLE
    )
    return (
        status,
        PartnerProfile(
            status=status,
            competent_english=competent,
            skilled=skilled,
            age=44,
            same_subclass_applicant=True,
            australian_citizen_or_pr=False,
        ),
    )


def _future_partner(profile: ApplicantProfile) -> tuple[PartnerStatus, PartnerProfile]:
    status = profile.future_partner_status
    if status is FuturePartnerStatus.NO_PARTNER_OR_AUSTRALIAN_PARTNER:
        return PartnerStatus.SINGLE, PartnerProfile(status=PartnerStatus.SINGLE)
    if status is FuturePartnerStatus.UNKNOWN:
        return PartnerStatus.UNKNOWN, PartnerProfile()
    if status is FuturePartnerStatus.NOT_ELIGIBLE:
        partner_status = PartnerStatus.PARTNER_NOT_POINTS_ELIGIBLE
        return (
            partner_status,
            PartnerProfile(
                status=partner_status,
                same_subclass_applicant=False,
                australian_citizen_or_pr=False,
                age=44,
            ),
        )
    education = {
        FuturePartnerEducation.NONE: EducationLevel.NONE,
        FuturePartnerEducation.BACHELOR: EducationLevel.BACHELOR,
        FuturePartnerEducation.DOCTORATE: EducationLevel.PHD,
        FuturePartnerEducation.UNKNOWN: EducationLevel.UNKNOWN,
    }[profile.future_partner_education]
    partner_status = PartnerStatus.PARTNER_POINTS_ELIGIBLE
    return (
        partner_status,
        PartnerProfile(
            status=partner_status,
            same_subclass_applicant=True,
            australian_citizen_or_pr=False,
            age=44,
            qualification=education,
            qualification_australian=(
                True
                if education in (EducationLevel.BACHELOR, EducationLevel.PHD)
                else None
                if education is EducationLevel.UNKNOWN
                else False
            ),
            recognised_standard=(
                True
                if education in (EducationLevel.BACHELOR, EducationLevel.PHD)
                else None
                if education is EducationLevel.UNKNOWN
                else False
            ),
            english_proficiency=_english_proficiency(
                profile.future_partner_english
            ),
        ),
    )


def _nomination_values(
    profile: ApplicantProfile,
) -> tuple[bool | None, bool | None, int | None, int | None]:
    state = _answer_value(profile.state_nomination)
    sponsorship = _answer_value(profile.accepted_family_sponsorship)
    group = (
        int(profile.future_state_group.value.split()[-1])
        if profile.future_state_group is not FutureStateGroup.UNKNOWN
        else None
    )
    if profile.subclass is VisaSubclass.SUBCLASS_491:
        if state is True or sponsorship is True:
            accepted = True
        elif state is False and sponsorship is False:
            accepted = False
        else:
            accepted = None
        return state, accepted, group, group
    return state, sponsorship, group, group


def _core_profile(
    profile: ApplicantProfile,
    *,
    future: bool,
) -> CoreApplicantProfile:
    education_level, qualification = _qualification(profile)
    if future:
        employment = EmploymentHistory(
            overseas_years=(
                profile.future_skilled_months / 12
                if profile.future_skilled_months is not None
                else None
            ),
            australian_years=0,
        )
        occupation_skill_level = {
            OccupationSkillLevel.LEVEL_1: 1,
            OccupationSkillLevel.LEVEL_2: 2,
            OccupationSkillLevel.LEVEL_3_TO_5: 3,
            OccupationSkillLevel.UNKNOWN: None,
        }[profile.occupation_skill_level]
        partner_status, partner = _future_partner(profile)
    else:
        employment = EmploymentHistory(
            overseas_years=(
                profile.overseas_skilled_months / 12
                if profile.overseas_skilled_months is not None
                else None
            ),
            australian_years=(
                profile.australian_skilled_months / 12
                if profile.australian_skilled_months is not None
                else None
            ),
        )
        occupation_skill_level = None
        partner_status, partner = _current_partner(profile)
    nomination, sponsorship, nomination_group, sponsorship_group = (
        _nomination_values(profile)
    )
    return CoreApplicantProfile(
        applicant_id="streamlit-assessment",
        age=profile.age_at_invitation,
        partner_status=partner_status,
        partner=partner,
        education_level=education_level,
        qualification=qualification,
        english_test=EnglishTestResult(
            proficiency=_english_proficiency(profile.english_level)
        ),
        employment=employment,
        occupation_code=profile.anzsco_code,
        occupation_skill_level=occupation_skill_level,
        nomination_confirmed=nomination,
        nomination_group=nomination_group,
        regional_sponsorship_accepted=sponsorship,
        regional_sponsorship_group=sponsorship_group,
        visa_subclasses=(profile.subclass.value,),
    )


def _category_name(
    category: CategoryPoints,
    subclass: VisaSubclass,
    *,
    future: bool,
) -> str:
    names = {
        "AGE": "Age",
        "ENGLISH": "English",
        "EMPLOYMENT": "Skilled employment",
        "EDUCATION": (
            "Education and priority skills"
            if future
            else "Educational qualification"
        ),
        "SPECIALIST_EDUCATION": "Specialist education",
        "AUSTRALIAN_STUDY": "Australian study",
        "PROFESSIONAL_YEAR": "Professional year",
        "COMMUNITY_LANGUAGE": "Credentialled community language",
        "REGIONAL_STUDY": "Regional study",
        "PARTNER": "Partner",
    }
    if category.category in names:
        return names[category.category]
    if future:
        return "Subclass nomination or sponsorship"
    return {
        VisaSubclass.SUBCLASS_189: "Nomination or sponsorship",
        VisaSubclass.SUBCLASS_190: "Subclass 190 nomination",
        VisaSubclass.SUBCLASS_491: "Subclass 491 nomination or sponsorship",
    }[subclass]


def _adapt_assessment(profile: ApplicantProfile, *, future: bool) -> PointsAssessment:
    application_date = REFORM_APPLICATION_DATE if future else _CURRENT_APPLICATION_DATE
    assessment = calculate_points_assessment(
        _core_profile(profile, future=future),
        profile.subclass.value,
        application_date,
        application_date,
    )
    lines = []
    for category in assessment.categories:
        unresolved = category.status == "UNKNOWN"
        name = _category_name(category, profile.subclass, future=future)
        provisional = (
            future
            and (
                (
                    category.category == "EDUCATION"
                    and profile.priority_skills is Answer.YES
                )
                or (
                    category.category == "NOMINATION"
                    and profile.future_state_group is not FutureStateGroup.UNKNOWN
                )
            )
        )
        lines.append(
            PointsLine(
                rule_id="/".join(category.rule_ids) if category.rule_ids else "None",
                category=name,
                points=category.points or 0,
                maximum_points=category.maximum_points,
                explanation=category.explanation,
                unresolved=unresolved,
                provisional=provisional,
            )
        )
    if future:
        lines.extend(
            (
                PointsLine(
                    rule_id="Removed",
                    category="Professional year",
                    points=0,
                    maximum_points=0,
                    explanation="The 2027 points test does not award Professional Year points.",
                ),
                PointsLine(
                    rule_id="Removed",
                    category="Specialist education",
                    points=0,
                    maximum_points=0,
                    explanation="The 2027 points test does not award specialist education points.",
                ),
            )
        )
    breakdown = tuple(lines)
    return PointsAssessment(
        subclass=profile.subclass,
        total_points=assessment.known_points,
        maximum_possible_points=assessment.maximum_possible_points,
        breakdown=breakdown,
        unresolved_categories=tuple(
            line.category for line in breakdown if line.unresolved
        ),
        rules_version=assessment.rules_version,
    )


def calculate_points(profile: ApplicantProfile) -> PointsAssessment:
    """Calculate current points through the centralized rules engine."""
    _validate_months(profile, future=False)
    return _adapt_assessment(profile, future=False)


def calculate_future_points(profile: ApplicantProfile) -> PointsAssessment:
    """Calculate 2027 points through the centralized rules engine."""
    _validate_months(profile, future=True)
    return _adapt_assessment(profile, future=True)


def compare_points(
    current: PointsAssessment,
    future: PointsAssessment,
) -> tuple[PointsComparisonRow, ...]:
    """Compare comparable categories while preserving uncertainty ranges."""
    groups = (
        ("Age", ("Age",), ("Age",)),
        ("English", ("English",), ("English",)),
        ("Skilled employment", ("Skilled employment",), ("Skilled employment",)),
        (
            "Education and priority skills",
            ("Educational qualification", "Specialist education"),
            ("Education and priority skills",),
        ),
        ("Australian study", ("Australian study",), ("Australian study",)),
        (
            "Credentialled community language",
            ("Credentialled community language",),
            ("Credentialled community language",),
        ),
        ("Regional study", ("Regional study",), ("Regional study",)),
        ("Professional year", ("Professional year",), ("Professional year",)),
        ("Partner", ("Partner",), ("Partner",)),
        (
            "Subclass nomination or sponsorship",
            (
                "Subclass 190 nomination",
                "Subclass 491 nomination or sponsorship",
                "Nomination or sponsorship",
            ),
            ("Subclass nomination or sponsorship",),
        ),
    )
    rows: list[PointsComparisonRow] = []
    for name, current_categories, future_categories in groups:
        current_lines = [
            line for line in current.breakdown if line.category in current_categories
        ]
        future_lines = [
            line for line in future.breakdown if line.category in future_categories
        ]
        current_minimum = sum(line.points for line in current_lines)
        current_maximum = sum(line.maximum_points for line in current_lines)
        future_minimum = sum(line.points for line in future_lines)
        future_maximum = sum(line.maximum_points for line in future_lines)
        rows.append(
            PointsComparisonRow(
                category=name,
                current_minimum=current_minimum,
                current_maximum=current_maximum,
                future_minimum=future_minimum,
                future_maximum=future_maximum,
                change_minimum=future_minimum - current_maximum,
                change_maximum=future_maximum - current_minimum,
            )
        )
    return tuple(rows)


def invitation_outlook(assessment: PointsAssessment) -> str:
    """Describe the current minimum without implying invitation probability."""
    if assessment.unresolved_categories:
        if assessment.total_points >= MINIMUM_POINTS_THRESHOLD:
            threshold_result = "The known self-reported points already meet"
        elif assessment.maximum_possible_points >= MINIMUM_POINTS_THRESHOLD:
            threshold_result = "The known points are below, but unresolved answers could reach"
        else:
            threshold_result = "Even the current upper estimate is below"
        return (
            f"{threshold_result} the {MINIMUM_POINTS_THRESHOLD}-point minimum score. "
            "This is not an invitation prediction, and no invitation probability or "
            "historical-round comparison is available. Complete the unknown answers and "
            "verify supporting evidence before relying on the estimate."
        )
    if assessment.total_points >= MINIMUM_POINTS_THRESHOLD:
        return (
            f"The self-reported score is at or above the {MINIMUM_POINTS_THRESHOLD}-point "
            "minimum score under the current points test. Meeting that minimum does not "
            "guarantee an invitation. This app cannot calculate an invitation probability; "
            "no invitation probability or validated applicant-pool model is available."
        )
    return (
        f"The self-reported score is below the {MINIMUM_POINTS_THRESHOLD}-point minimum "
        "score. This app cannot calculate an invitation probability; no invitation "
        "probability is available. This is not a complete visa-eligibility assessment; "
        "verify all details and current requirements."
    )
