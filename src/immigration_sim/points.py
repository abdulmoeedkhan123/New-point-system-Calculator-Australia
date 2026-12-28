"""Self-reported GSM points assessment using Schedule 6D."""

from dataclasses import dataclass
from enum import Enum


MINIMUM_POINTS_THRESHOLD = 65
RULES_VERSION = "Migration Regulations 1994, compilation 296 (2026-12-16)"
RULES_SOURCE = (
    "https://www.legislation.gov.au/F1996B03551/2026-12-16/"
    "2026-12-16/text/original/epub/OEBPS/document_3/document_3.html"
)


class VisaSubclass(str, Enum):
    SUBCLASS_189 = "189"
    SUBCLASS_190 = "190"
    SUBCLASS_491 = "491"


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


@dataclass(frozen=True)
class PointsLine:
    """One explainable points category."""

    rule_id: str
    category: str
    points: int
    maximum_points: int
    explanation: str
    unresolved: bool = False


@dataclass(frozen=True)
class PointsAssessment:
    """Points estimate and unresolved information for a profile."""

    subclass: VisaSubclass
    total_points: int
    maximum_possible_points: int
    breakdown: tuple[PointsLine, ...]
    unresolved_categories: tuple[str, ...]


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
) -> PointsLine:
    return PointsLine(
        rule_id=rule_id,
        category=name,
        points=points,
        maximum_points=maximum_points,
        explanation=explanation,
        unresolved=unresolved,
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
    )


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
