from dataclasses import replace

from immigration_sim.points import (
    Answer,
    ApplicantProfile,
    EnglishLevel,
    FuturePartnerStatus,
    FutureStateGroup,
    OccupationSkillLevel,
    PartnerQualification,
    Qualification,
    VisaSubclass,
    calculate_future_points,
    calculate_points,
)


def profile() -> ApplicantProfile:
    return ApplicantProfile(
        subclass=VisaSubclass.SUBCLASS_190,
        age_at_invitation=32,
        english_level=EnglishLevel.SUPERIOR,
        overseas_skilled_months=120,
        australian_skilled_months=120,
        qualification=Qualification.BACHELOR,
        specialist_education=Answer.NO,
        australian_study=Answer.YES,
        professional_year=Answer.NO,
        credentialled_community_language=Answer.NO,
        regional_study=Answer.YES,
        partner_qualification=PartnerQualification.NO_PARTNER_OR_AUSTRALIAN_PARTNER,
        state_nomination=Answer.YES,
        accepted_family_sponsorship=Answer.NO,
        future_skilled_months=24,
        occupation_skill_level=OccupationSkillLevel.LEVEL_1,
        priority_skills=Answer.NO,
        future_partner_status=FuturePartnerStatus.NO_PARTNER_OR_AUSTRALIAN_PARTNER,
        future_state_group=FutureStateGroup.GROUP_3,
    )


def test_current_adapter_uses_central_rules_version() -> None:
    assessment = calculate_points(profile())

    assert assessment.rules_version == "MGR1994-C296"
    assert assessment.total_points == 110
    assert {line.rule_id for line in assessment.breakdown} >= {
        "6D12",
        "6D21",
        "6D121",
    }


def test_future_adapter_uses_central_rules_version_and_deferred_inputs() -> None:
    assessment = calculate_future_points(profile())

    assert assessment.rules_version == "MGR1994-PTREFORM-2026"
    assert assessment.total_points == 157
    nomination = next(
        line
        for line in assessment.breakdown
        if line.category == "Subclass nomination or sponsorship"
    )
    assert nomination.rule_id == "6D93"
    assert nomination.provisional


def test_unknown_priority_preserves_known_central_qualification_points() -> None:
    assessment = calculate_future_points(
        replace(
            profile(),
            qualification=Qualification.BACHELOR,
            priority_skills=Answer.UNKNOWN,
        )
    )
    education = next(
        line
        for line in assessment.breakdown
        if line.category == "Education and priority skills"
    )

    assert education.points == 20
    assert education.maximum_points == 50
    assert education.unresolved
