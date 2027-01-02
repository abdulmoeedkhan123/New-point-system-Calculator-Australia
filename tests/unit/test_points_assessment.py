from datetime import date
from dataclasses import replace

from immigration_sim import (
    ApplicantProfile,
    EducationLevel,
    EmploymentHistory,
    EnglishProficiency,
    EnglishTestResult,
    EnglishTestType,
    EmploymentHistory,
    PartnerProfile,
    PartnerStatus,
    Qualification,
    calculate_points_assessment,
)


def complete_profile() -> ApplicantProfile:
    return ApplicantProfile(
        applicant_id="complete",
        age=32,
        partner_status=PartnerStatus.SINGLE,
        partner=PartnerProfile(status=PartnerStatus.SINGLE),
        education_level=EducationLevel.PHD,
        qualification=Qualification(
            level=EducationLevel.PHD,
            australian=True,
            recognised_standard=False,
            trade_qualification=False,
            assessing_authority_suitable=False,
            australian_study_requirement=True,
            specialist_education=True,
            professional_year=True,
            credentialled_community_language=True,
            regional_study=True,
            priority_skills_met=True,
        ),
        english_test=EnglishTestResult(
            test_type=EnglishTestType.IELTS,
            test_date=date(2026, 1, 1),
            listening_score=8,
            reading_score=8,
            writing_score=8,
            speaking_score=8,
            at_test_center=True,
        ),
        employment=EmploymentHistory(overseas_years=8, australian_years=8),
        occupation_code="261313",
        occupation_skill_level=1,
        nomination_confirmed=True,
        nomination_group=3,
        regional_sponsorship_accepted=True,
        regional_sponsorship_group=3,
    )


def category(assessment, name: str):
    return next(item for item in assessment.categories if item.category == name)


def test_current_rules_calculate_complete_subclass_190_breakdown() -> None:
    assessment = calculate_points_assessment(
        complete_profile(),
        "190",
        date(2026, 12, 27),
        date(2026, 12, 27),
    )

    assert assessment.status == "COMPLETE"
    assert assessment.total_points == 135
    assert category(assessment, "EMPLOYMENT").points == 20
    assert category(assessment, "REGIONAL_STUDY").points == 5
    assert category(assessment, "NOMINATION").points == 5


def test_reformed_rules_include_regional_study_and_group_nomination_points() -> None:
    assessment = calculate_points_assessment(
        complete_profile(),
        "190",
        date(2027, 7, 1),
        date(2027, 7, 1),
    )

    assert assessment.status == "COMPLETE"
    assert assessment.total_points == 192
    assert category(assessment, "ENGLISH").points == 40
    assert category(assessment, "REGIONAL_STUDY").points == 5
    assert category(assessment, "REGIONAL_STUDY").rule_ids == ("6D71",)
    assert category(assessment, "NOMINATION").points == 15
    assert category(assessment, "NOMINATION").rule_ids == ("6D93",)


def test_missing_applicant_information_is_not_reported_as_a_complete_total() -> None:
    assessment = calculate_points_assessment(
        ApplicantProfile(applicant_id="partial"),
        "189",
        date(2026, 12, 27),
        date(2026, 12, 27),
    )

    assert assessment.status == "INCOMPLETE"
    assert assessment.total_points is None
    assert assessment.known_points == 0


def test_priority_skills_can_earn_reformed_education_points_without_a_degree() -> None:
    profile = complete_profile()
    profile = replace(
        profile,
        education_level=EducationLevel.UNKNOWN,
        qualification=Qualification(priority_skills_met=True),
    )

    assessment = calculate_points_assessment(
        profile,
        "189",
        date(2027, 7, 1),
        date(2027, 7, 1),
    )

    assert category(assessment, "EDUCATION").points == 50
    assert category(assessment, "EDUCATION").rule_ids == ("6D41",)


def test_regional_study_points_require_the_australian_study_requirement() -> None:
    profile = complete_profile()
    profile = replace(
        profile,
        qualification=replace(
            profile.qualification,
            australian_study_requirement=False,
            regional_study=True,
        ),
    )

    assessment = calculate_points_assessment(
        profile,
        "190",
        date(2026, 12, 27),
        date(2026, 12, 27),
    )

    assert category(assessment, "REGIONAL_STUDY").points == 0


def test_current_subclass_189_has_regional_but_no_nomination_points() -> None:
    assessment = calculate_points_assessment(
        complete_profile(),
        "189",
        date(2026, 12, 27),
        date(2026, 12, 27),
    )

    assert category(assessment, "NOMINATION").points == 0
    assert category(assessment, "NOMINATION").status == "NOT_APPLICABLE"
    assert category(assessment, "REGIONAL_STUDY").points == 5
    assert category(assessment, "REGIONAL_STUDY").status == "AWARDED"


def test_subclass_491_nomination_is_distinct_from_subclass_190_nomination() -> None:
    assessment = calculate_points_assessment(
        complete_profile(),
        "491",
        date(2026, 12, 27),
        date(2026, 12, 27),
    )

    assert category(assessment, "NOMINATION").points == 15
    assert category(assessment, "NOMINATION").rule_ids == ("6D131",)


def test_current_category_breakdown_reconciles_to_total() -> None:
    assessment = calculate_points_assessment(
        complete_profile(),
        "190",
        date(2026, 12, 27),
        date(2026, 12, 27),
    )

    assert assessment.status == "COMPLETE"
    assert assessment.known_points == assessment.total_points
    assert sum(
        item.points
        for item in assessment.categories
        if item.points is not None
    ) == assessment.total_points


def test_all_supported_subclasses_return_complete_current_rule_breakdowns() -> None:
    for subclass in ("189", "190", "491"):
        assessment = calculate_points_assessment(
            complete_profile(),
            subclass,
            date(2026, 12, 27),
            date(2026, 12, 27),
        )

        assert assessment.status == "COMPLETE"
        assert assessment.total_points is not None
        assert assessment.known_points == assessment.total_points
        assert all(item.points is not None for item in assessment.categories)


def test_unknown_current_employment_preserves_known_period_points() -> None:
    profile = complete_profile()
    profile = replace(
        profile,
        employment=EmploymentHistory(overseas_years=8, australian_years=None),
    )

    assessment = calculate_points_assessment(
        profile,
        "189",
        date(2026, 12, 27),
        date(2026, 12, 27),
    )
    employment = category(assessment, "EMPLOYMENT")

    assert employment.status == "UNKNOWN"
    assert employment.points == 15
    assert employment.maximum_points == 20


def test_reformed_partner_unknown_education_preserves_english_subtotal() -> None:
    profile = complete_profile()
    profile = replace(
        profile,
        partner_status=PartnerStatus.PARTNER_POINTS_ELIGIBLE,
        partner=PartnerProfile(
            status=PartnerStatus.PARTNER_POINTS_ELIGIBLE,
            same_subclass_applicant=True,
            australian_citizen_or_pr=False,
            age=44,
            qualification=EducationLevel.UNKNOWN,
            qualification_australian=None,
            recognised_standard=None,
            english_proficiency=EnglishProficiency.SUPERIOR,
        ),
    )

    assessment = calculate_points_assessment(
        profile,
        "189",
        date(2027, 7, 1),
        date(2027, 7, 1),
    )
    partner = category(assessment, "PARTNER")

    assert partner.status == "UNKNOWN"
    assert partner.points == 10
    assert partner.maximum_points == 20
