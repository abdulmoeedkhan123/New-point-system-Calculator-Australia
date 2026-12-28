"""Self-reported GSM points assessment using Schedule 6D."""

from dataclasses import dataclass
from enum import Enum


MINIMUM_POINTS_THRESHOLD = 65
RULES_VERSION = "Migration Regulations 1994, compilation 296 (2026-12-16)"
RULES_SOURCE = (
    "https://www.legislation.gov.au/F1996B03551/2026-12-16/"
    "2026-12-16/text/original/epub/OEBPS/document_3/document_3.html"
)
FUTURE_RULES_VERSION = (
    "Migration Amendment (Points Test Reform) Regulations 2026 "
    "(F2026L01742), Schedule 6D effective 2027-07-01"
)
FUTURE_RULES_SOURCE = "https://www.legislation.gov.au/F2026L01742/asmade/text"
FUTURE_ANNOUNCEMENT_SOURCE = (
    "https://www.homeaffairs.gov.au/news-subsite/Pages/2026-Dec/"
    "new-skilled-visa-points-test-what-you-need-to-know.aspx"
)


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
    NO_PARTNER_OR_AUSTRALIAN_PARTNER = "No partner, or partner is an Australian citizen/permanent resident"
    SKILLED_PARTNER = "Partner meets skilled-partner requirements (10 points)"
    COMPETENT_ENGLISH_PARTNER = "Partner has competent English only (5 points)"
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
    """Applicant details relevant to the Schedule 6D points test."""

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


@dataclass(frozen=True)
class PointsLine:
    """One explainable points category."""

    rule_id: str
    category: str
    points: int
    maximum_points: int
    explanation: str
    unresolved: bool = False
    provisional: bool = False


@dataclass(frozen=True)
class PointsAssessment:
    """Points estimate and unresolved information for a profile."""

    subclass: VisaSubclass
    total_points: int
    maximum_possible_points: int
    breakdown: tuple[PointsLine, ...]
    unresolved_categories: tuple[str, ...]
    rules_version: str = RULES_VERSION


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


def _employment_points(months: int, *, australian: bool) -> int:
    if australian:
        if months >= 96:
            return 20
        if months >= 60:
            return 15
        if months >= 36:
            return 10
        if months >= 12:
            return 5
        return 0
    if months >= 96:
        return 15
    if months >= 60:
        return 10
    if months >= 36:
        return 5
    return 0


def _category(
    rule_id: str,
    name: str,
    points: int,
    maximum_points: int,
    explanation: str,
    unresolved: bool = False,
    provisional: bool = False,
) -> PointsLine:
    return PointsLine(
        rule_id=rule_id,
        category=name,
        points=points,
        maximum_points=maximum_points,
        explanation=explanation,
        unresolved=unresolved,
        provisional=provisional,
    )


def calculate_points(profile: ApplicantProfile) -> PointsAssessment:
    """Calculate an indicative, self-reported Schedule 6D points estimate."""
    for label, months in (
        ("Overseas", profile.overseas_skilled_months),
        ("Australian", profile.australian_skilled_months),
    ):
        if months is not None and not 0 <= months <= 120:
            raise ValueError(f"{label} skilled employment months must be between 0 and 120.")
    if profile.age_at_invitation is not None and not 0 <= profile.age_at_invitation <= 120:
        raise ValueError("Age at invitation must be between 0 and 120.")

    lines: list[PointsLine] = []
    age = profile.age_at_invitation
    if age is None:
        lines.append(_category("6D11-6D14", "Age", 0, 30, "Age is unknown.", True))
    else:
        age_points = (
            25 if 18 <= age < 25 else
            30 if 25 <= age < 33 else
            25 if 33 <= age < 40 else
            15 if 40 <= age < 45 else 0
        )
        lines.append(
            _category(
                "6D11-6D14",
                "Age",
                age_points,
                age_points,
                f"Age {age} at the intended invitation date.",
            )
        )

    english_points = {
        EnglishLevel.BELOW_COMPETENT: 0,
        EnglishLevel.COMPETENT: 0,
        EnglishLevel.PROFICIENT: 10,
        EnglishLevel.SUPERIOR: 20,
    }
    if profile.english_level == EnglishLevel.UNKNOWN:
        lines.append(_category("6D21-6D22", "English", 0, 20, "English level is unknown.", True))
    else:
        points = english_points[profile.english_level]
        lines.append(
            _category(
                "6D21-6D22",
                "English",
                points,
                points,
                f"Self-reported level: {profile.english_level.value}. "
                "Test scores, test type, validity, and the separate English requirement "
                "have not been verified.",
            )
        )

    overseas = profile.overseas_skilled_months
    australian = profile.australian_skilled_months
    known_employment_points = (
        (_employment_points(overseas, australian=False) if overseas is not None else 0)
        + (_employment_points(australian, australian=True) if australian is not None else 0)
    )
    employment_unresolved = overseas is None or australian is None
    employment_max = 20 if employment_unresolved else min(known_employment_points, 20)
    employment_points = min(known_employment_points, 20)
    employment_detail = (
        f"Known qualifying experience contributes {employment_points} points before "
        "the combined 20-point cap."
    )
    if employment_unresolved:
        employment_detail += (
            " At least one experience period is unknown; provide both to complete this category."
        )
    lines.append(
        _category(
            "6D31-6D51",
            "Skilled employment",
            employment_points,
            employment_max,
            employment_detail
            + " Experience must be in the nominated or a closely related skilled occupation "
            "during the 10 years before the intended invitation.",
            employment_unresolved,
        )
    )

    qualification_points = {
        Qualification.NONE: 0,
        Qualification.TRADE_OR_DIPLOMA: 10,
        Qualification.BACHELOR: 15,
        Qualification.DOCTORATE: 20,
        Qualification.ASSESSING_AUTHORITY: 10,
    }
    if profile.qualification == Qualification.UNKNOWN:
        lines.append(
            _category("6D71-6D75", "Educational qualification", 0, 20, "Qualification is unknown.", True)
        )
    else:
        points = qualification_points[profile.qualification]
        lines.append(
            _category(
                "6D71-6D75",
                "Educational qualification",
                points,
                points,
                f"Self-reported qualification: {profile.qualification.value}. "
                "Recognition and evidence have not been verified.",
            )
        )

    for rule_id, name, answer, points, condition in (
        ("6D7A1", "Specialist education", profile.specialist_education, 10,
         "A qualifying specialist educational qualification."),
        ("6D81", "Australian study", profile.australian_study, 5,
         "The Australian study requirement."),
        ("6D61", "Professional year", profile.professional_year, 5,
         "A qualifying 12-month Australian professional year in the 48 months before invitation."),
        ("6D91", "Credentialled community language", profile.credentialled_community_language, 5,
         "A language qualification recognised under the applicable instrument."),
        ("6D101", "Regional study", profile.regional_study, 5,
         "Australian study meeting all designated regional-area, residence, and mode requirements."),
    ):
        unresolved = answer == Answer.UNKNOWN
        awarded = points if answer == Answer.YES else 0
        lines.append(
            _category(
                rule_id,
                name,
                awarded,
                points if unresolved else awarded,
                f"{condition} " + (
                    "Eligibility is self-reported and has not been verified."
                    if answer == Answer.YES else
                    "Eligibility has not been confirmed."
                    if unresolved else
                    "No points claimed."
                ),
                unresolved,
            )
        )

    partner_points = {
        PartnerQualification.NO_PARTNER_OR_AUSTRALIAN_PARTNER: 10,
        PartnerQualification.SKILLED_PARTNER: 10,
        PartnerQualification.COMPETENT_ENGLISH_PARTNER: 5,
        PartnerQualification.NO_QUALIFYING_PARTNER_POINTS: 0,
    }
    if profile.partner_qualification == PartnerQualification.UNKNOWN:
        lines.append(_category("6D111-6D113", "Partner", 0, 10, "Partner information is unknown.", True))
    else:
        points = partner_points[profile.partner_qualification]
        lines.append(
            _category(
                "6D111-6D113",
                "Partner",
                points,
                points,
                f"Self-reported partner category: {profile.partner_qualification.value}. "
                "Required partner conditions and evidence have not been verified.",
            )
        )

    nomination_unresolved = False
    nomination_points = 0
    nomination_max = 0
    if profile.subclass == VisaSubclass.SUBCLASS_190:
        nomination_unresolved = profile.state_nomination == Answer.UNKNOWN
        nomination_points = 5 if profile.state_nomination == Answer.YES else 0
        nomination_max = 5 if nomination_unresolved else nomination_points
        nomination_text = "State or Territory nomination is self-reported."
        if profile.state_nomination == Answer.NO:
            nomination_text = "No State or Territory nomination points claimed."
        elif nomination_unresolved:
            nomination_text = "State or Territory nomination status is unknown."
        lines.append(
            _category(
                "6D121",
                "Subclass 190 nomination",
                nomination_points,
                nomination_max,
                nomination_text + " The nomination must not have been withdrawn.",
                nomination_unresolved,
            )
        )
    elif profile.subclass == VisaSubclass.SUBCLASS_491:
        nomination_confirmed = profile.state_nomination == Answer.YES
        sponsorship_confirmed = profile.accepted_family_sponsorship == Answer.YES
        nomination_unresolved = (
            not nomination_confirmed
            and not sponsorship_confirmed
            and (
                profile.state_nomination == Answer.UNKNOWN
                or profile.accepted_family_sponsorship == Answer.UNKNOWN
            )
        )
        nomination_points = 15 if nomination_confirmed or sponsorship_confirmed else 0
        nomination_max = 15 if nomination_unresolved else nomination_points
        lines.append(
            _category(
                "6D131",
                "Subclass 491 nomination or sponsorship",
                nomination_points,
                nomination_max,
                "15 points apply if qualifying State or Territory nomination is not withdrawn, "
                "or the Minister has accepted the family sponsorship. "
                + (
                    "At least one qualifying basis is self-reported."
                    if nomination_points else
                    "No qualifying basis is claimed."
                    if not nomination_unresolved else
                    "Nomination or sponsorship status is unknown."
                ),
                nomination_unresolved,
            )
        )
    else:
        lines.append(
            _category(
                "6D121/6D131",
                "Nomination or sponsorship",
                0,
                0,
                "No nomination or sponsorship points are available for subclass 189.",
            )
        )

    return PointsAssessment(
        subclass=profile.subclass,
        total_points=sum(line.points for line in lines),
        maximum_possible_points=sum(line.maximum_points for line in lines),
        breakdown=tuple(lines),
        unresolved_categories=tuple(line.category for line in lines if line.unresolved),
        rules_version=RULES_VERSION,
    )


def calculate_future_points(profile: ApplicantProfile) -> PointsAssessment:
    """Calculate a 2027 Schedule 6D scenario using enacted future points values."""
    if profile.age_at_invitation is not None and not 0 <= profile.age_at_invitation <= 120:
        raise ValueError("Age at invitation must be between 0 and 120.")
    months = profile.future_skilled_months
    if months is not None and not 0 <= months <= 120:
        raise ValueError("Future-system skilled employment months must be between 0 and 120.")

    lines: list[PointsLine] = []
    age = profile.age_at_invitation
    if age is None:
        lines.append(_category("6D11-6D17", "Age", 0, 40, "Age at invitation is unknown.", True))
    else:
        age_points = (
            35 if 18 <= age <= 20 else
            40 if 21 <= age <= 29 else
            32 if 30 <= age <= 33 else
            24 if 34 <= age <= 36 else
            16 if 37 <= age <= 39 else
            8 if 40 <= age <= 41 else
            4 if 42 <= age <= 43 else 0
        )
        lines.append(
            _category(
                "6D11-6D17",
                "Age",
                age_points,
                age_points,
                f"Age {age} at the intended invitation date.",
            )
        )

    english_points = {
        EnglishLevel.BELOW_COMPETENT: 0,
        EnglishLevel.COMPETENT: 0,
        EnglishLevel.PROFICIENT: 20,
        EnglishLevel.SUPERIOR: 40,
    }
    if profile.english_level == EnglishLevel.UNKNOWN:
        lines.append(_category("6D21-6D22", "English", 0, 40, "English level is unknown.", True))
    else:
        points = english_points[profile.english_level]
        lines.append(
            _category(
                "6D21-6D22",
                "English",
                points,
                points,
                f"Self-reported level: {profile.english_level.value}. Test scores, test type, "
                "validity, and the separate English requirement have not been verified.",
            )
        )

    work_maximum = 0
    work_points = 0
    work_unresolved = False
    if months is None:
        if profile.occupation_skill_level == OccupationSkillLevel.LEVEL_1:
            work_maximum = 20
        elif profile.occupation_skill_level == OccupationSkillLevel.LEVEL_2:
            work_maximum = 10
        elif profile.occupation_skill_level == OccupationSkillLevel.UNKNOWN:
            work_maximum = 20
        work_unresolved = work_maximum > 0
        work_explanation = "Total qualifying skilled employment months are unknown."
    elif months < 24:
        work_explanation = "At least 24 qualifying months in the prior 10 years are required."
    elif profile.occupation_skill_level == OccupationSkillLevel.LEVEL_1:
        work_points = work_maximum = 20
        work_explanation = "At least 24 months at ANZSCO Skill Level 1."
    elif profile.occupation_skill_level == OccupationSkillLevel.LEVEL_2:
        work_points = work_maximum = 10
        work_explanation = "At least 24 months at ANZSCO Skill Level 2."
    elif profile.occupation_skill_level == OccupationSkillLevel.LEVEL_3_TO_5:
        work_explanation = "The 2027 points test awards no work points for Skill Levels 3–5."
    else:
        work_maximum = 20
        work_unresolved = True
        work_explanation = "Occupation skill level is unknown."
    lines.append(
        _category(
            "6D31-6D32",
            "Skilled employment",
            work_points,
            work_maximum,
            work_explanation
            + " The 2027 rule combines qualifying Australian and overseas work in the "
            "nominated or closely related occupation.",
            work_unresolved,
        )
    )

    qualification_points = {
        Qualification.NONE: 0,
        Qualification.TRADE_OR_DIPLOMA: 10,
        Qualification.BACHELOR: 20,
        Qualification.DOCTORATE: 50,
        Qualification.ASSESSING_AUTHORITY: 10,
    }
    if profile.priority_skills == Answer.YES:
        education_points = education_maximum = 50
        education_unresolved = False
        education_explanation = (
            "50 points are included as a provisional scenario claim for meeting the priority "
            "skills requirement; its occupation and detailed conditions are not yet published."
        )
        education_provisional = True
    elif profile.priority_skills == Answer.UNKNOWN:
        education_points = (
            qualification_points[profile.qualification]
            if profile.qualification != Qualification.UNKNOWN else 0
        )
        education_maximum = 50
        education_unresolved = True
        education_explanation = (
            "Priority-skills status is unknown. The shown points are the qualification "
            "fallback; up to 50 points are possible if the priority requirement is met. "
            "Its detailed requirements will be set by a future Ministerial instrument."
        )
        education_provisional = False
    elif profile.qualification == Qualification.UNKNOWN:
        education_points = 0
        education_maximum = 50
        education_unresolved = True
        education_explanation = "Education category is unknown; the highest listed award is 50."
        education_provisional = False
    else:
        education_points = qualification_points[profile.qualification]
        education_maximum = education_points
        education_unresolved = False
        education_explanation = (
            f"Self-reported qualification: {profile.qualification.value}. "
            "Recognition and evidence have not been verified."
        )
        education_provisional = False
    lines.append(
        _category(
            "6D41-6D46",
            "Education and priority skills",
            education_points,
            education_maximum,
            education_explanation
            + " Only one qualification in this part can be counted; priority skills and "
            "education points do not stack.",
            education_unresolved,
            education_provisional,
        )
    )

    for rule_id, name, answer, points, applies in (
        ("6D51", "Australian study", profile.australian_study, 5, True),
        ("6D61", "Credentialled community language", profile.credentialled_community_language, 5, True),
        ("6D71", "Regional study", profile.regional_study, 5,
         profile.subclass in (VisaSubclass.SUBCLASS_190, VisaSubclass.SUBCLASS_491)),
    ):
        unresolved = applies and answer == Answer.UNKNOWN
        awarded = points if applies and answer == Answer.YES else 0
        lines.append(
            _category(
                rule_id,
                name,
                awarded,
                points if unresolved else awarded,
                (
                    "This qualification is not available under the 2027 test for subclass 189."
                    if not applies else
                    "Eligibility is self-reported and has not been verified."
                    if answer == Answer.YES else
                    "Eligibility is unknown."
                    if unresolved else
                    "No points claimed."
                ),
                unresolved,
            )
        )

    lines.append(
        _category(
            "Removed",
            "Professional year",
            0,
            0,
            "The 2027 points test does not award Professional Year points.",
        )
    )
    lines.append(
        _category(
            "Removed",
            "Specialist education",
            0,
            0,
            "The 2027 points test does not award specialist education points.",
        )
    )

    if profile.future_partner_status == FuturePartnerStatus.NO_PARTNER_OR_AUSTRALIAN_PARTNER:
        partner_points = partner_maximum = 20
        partner_unresolved = False
        partner_explanation = "20 points for no partner, or a partner who is an Australian citizen or permanent resident."
    elif profile.future_partner_status == FuturePartnerStatus.NOT_ELIGIBLE:
        partner_points = partner_maximum = 0
        partner_unresolved = False
        partner_explanation = "No 2027 partner points claimed."
    elif profile.future_partner_status == FuturePartnerStatus.UNKNOWN:
        partner_points = 0
        partner_maximum = 20
        partner_unresolved = True
        partner_explanation = "Partner eligibility is unknown."
    else:
        base_points = {
            FuturePartnerEducation.NONE: 0,
            FuturePartnerEducation.BACHELOR: 5,
            FuturePartnerEducation.DOCTORATE: 10,
        }
        language_bonus = {
            EnglishLevel.BELOW_COMPETENT: 0,
            EnglishLevel.COMPETENT: 0,
            EnglishLevel.PROFICIENT: 5,
            EnglishLevel.SUPERIOR: 10,
        }
        partner_unresolved = (
            profile.future_partner_education == FuturePartnerEducation.UNKNOWN
            or profile.future_partner_english == EnglishLevel.UNKNOWN
        )
        if profile.future_partner_education == FuturePartnerEducation.UNKNOWN:
            partner_points = (
                language_bonus.get(profile.future_partner_english, 0)
                if profile.future_partner_english != EnglishLevel.UNKNOWN
                else 0
            )
            partner_maximum = (
                20 if profile.future_partner_english == EnglishLevel.UNKNOWN
                else 10 + language_bonus[profile.future_partner_english]
            )
        else:
            partner_points = base_points[profile.future_partner_education]
            if profile.future_partner_english != EnglishLevel.UNKNOWN:
                partner_points += language_bonus[profile.future_partner_english]
            partner_maximum = (
                partner_points + 10
                if profile.future_partner_english == EnglishLevel.UNKNOWN
                else partner_points
            )
        partner_explanation = (
            "Self-reported partner education and English points. The partner must meet the "
            "2027 same-subclass, under-45, and non-Australian-citizen/permanent-resident rules; "
            "evidence has not been verified."
        )
    lines.append(
        _category(
            "6D81-6D89",
            "Partner",
            partner_points,
            partner_maximum,
            partner_explanation,
            partner_unresolved,
        )
    )

    nomination_basis = profile.state_nomination
    if profile.subclass == VisaSubclass.SUBCLASS_491:
        if profile.accepted_family_sponsorship == Answer.YES:
            nomination_basis = Answer.YES
        elif nomination_basis != Answer.YES and profile.accepted_family_sponsorship == Answer.UNKNOWN:
            nomination_basis = Answer.UNKNOWN

    nomination_rule = (
        "6D91-6D95" if profile.subclass == VisaSubclass.SUBCLASS_190 else "6D101-6D105"
    )
    if profile.subclass == VisaSubclass.SUBCLASS_189:
        lines.append(
            _category(
                "6D91-6D105",
                "Subclass nomination or sponsorship",
                0,
                0,
                "No State or Territory nomination points are available for subclass 189.",
            )
        )
    elif nomination_basis == Answer.NO:
        lines.append(
            _category(
                nomination_rule,
                "Subclass nomination or sponsorship",
                0,
                0,
                "No qualifying nomination or sponsorship points claimed.",
            )
        )
    elif nomination_basis == Answer.UNKNOWN:
        lines.append(
            _category(
                nomination_rule,
                "Subclass nomination or sponsorship",
                0,
                25,
                "Nomination or sponsorship status is unknown.",
                True,
            )
        )
    else:
        group_points = {
            FutureStateGroup.GROUP_1: 5,
            FutureStateGroup.GROUP_2: 10,
            FutureStateGroup.GROUP_3: 15,
            FutureStateGroup.GROUP_4: 20,
            FutureStateGroup.GROUP_5: 25,
        }
        if profile.future_state_group == FutureStateGroup.UNKNOWN:
            lines.append(
                _category(
                    nomination_rule,
                    "Subclass nomination or sponsorship",
                    5,
                    25,
                    "A qualifying basis is self-reported. State and Territory group assignments "
                    "have not yet been published; the possible points are 5–25.",
                    True,
                )
            )
        else:
            points = group_points[profile.future_state_group]
            lines.append(
                _category(
                    nomination_rule,
                    "Subclass nomination or sponsorship",
                    points,
                    points,
                    f"Scenario assumes {profile.future_state_group.value}. Official State and "
                    "Territory group assignments have not yet been published.",
                    provisional=True,
                )
            )

    return PointsAssessment(
        subclass=profile.subclass,
        total_points=sum(line.points for line in lines),
        maximum_possible_points=sum(line.maximum_points for line in lines),
        breakdown=tuple(lines),
        unresolved_categories=tuple(line.category for line in lines if line.unresolved),
        rules_version=FUTURE_RULES_VERSION,
    )


def compare_points(
    current: PointsAssessment,
    future: PointsAssessment,
) -> tuple[PointsComparisonRow, ...]:
    """Compare each comparable Schedule 6D category, preserving score ranges."""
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
        current_lines = [line for line in current.breakdown if line.category in current_categories]
        future_lines = [line for line in future.breakdown if line.category in future_categories]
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
    """Describe the points threshold without implying an invitation probability."""
    if assessment.unresolved_categories:
        if assessment.total_points >= MINIMUM_POINTS_THRESHOLD:
            threshold_result = "The known self-reported points already meet"
        elif assessment.maximum_possible_points >= MINIMUM_POINTS_THRESHOLD:
            threshold_result = "The known points are below, but unresolved answers could reach"
        else:
            threshold_result = "Even the current upper estimate is below"
        return (
            f"{threshold_result} the {MINIMUM_POINTS_THRESHOLD}-point minimum score. "
            "This is not an invitation prediction, and no invitation probability is "
            "or historical-round comparison is available in this version. "
            "Complete the unknown answers and verify supporting evidence "
            "before relying on the estimate."
        )
    if assessment.total_points >= MINIMUM_POINTS_THRESHOLD:
        return (
            f"The self-reported score is at or above the {MINIMUM_POINTS_THRESHOLD}-point "
            "minimum score to be eligible for an invitation under the points test. "
            "Meeting that minimum does not guarantee an "
            "invitation. Historical invitation data is not integrated and there is no "
            "validated applicant-pool model, so this app cannot calculate an invitation "
            "probability or promise permanent residency."
        )
    return (
        f"The self-reported score is below the {MINIMUM_POINTS_THRESHOLD}-point minimum "
        "score to be eligible for an invitation under the points test. The current inputs "
        "do not meet that minimum. This is not "
        "a complete visa-eligibility assessment; no invitation probability or "
        "historical-round comparison is available in this version. Verify all details "
        "and current requirements."
    )
