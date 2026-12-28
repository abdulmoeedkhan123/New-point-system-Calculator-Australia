from dataclasses import replace

import pytest

from immigration_sim.points import (
    Answer,
    ApplicantProfile,
    EnglishLevel,
    PartnerQualification,
    Qualification,
    VisaSubclass,
    calculate_points,
    invitation_outlook,
)


def profile(**changes):
    applicant = ApplicantProfile(
        subclass=VisaSubclass.SUBCLASS_189,
        age_at_invitation=32,
        english_level=EnglishLevel.COMPETENT,
        overseas_skilled_months=0,
        australian_skilled_months=0,
        qualification=Qualification.NONE,
        specialist_education=Answer.NO,
        australian_study=Answer.NO,
        professional_year=Answer.NO,
        credentialled_community_language=Answer.NO,
        regional_study=Answer.NO,
        partner_qualification=PartnerQualification.NO_QUALIFYING_PARTNER_POINTS,
        state_nomination=Answer.NO,
        accepted_family_sponsorship=Answer.NO,
    )
    return replace(applicant, **changes)


def points_for(assessment, category):
    return next(item.points for item in assessment.breakdown if item.category == category)


@pytest.mark.parametrize(
    ("age", "expected"),
    [(17, 0), (18, 25), (24, 25), (25, 30), (32, 30), (33, 25),
     (39, 25), (40, 15), (44, 15), (45, 0)],
)
def test_age_points_boundaries(age, expected):
    assessment = calculate_points(profile(age_at_invitation=age))
    assert points_for(assessment, "Age") == expected


@pytest.mark.parametrize(
    ("months", "expected"),
    [(35, 0), (36, 5), (60, 10), (96, 15), (120, 15)],
)
def test_overseas_employment_points_thresholds(months, expected):
    assessment = calculate_points(profile(overseas_skilled_months=months))
    assert points_for(assessment, "Skilled employment") == expected


@pytest.mark.parametrize(
    ("months", "expected"),
    [(11, 0), (12, 5), (36, 10), (60, 15), (96, 20), (120, 20)],
)
def test_australian_employment_points_thresholds(months, expected):
    assessment = calculate_points(profile(australian_skilled_months=months))
    assert points_for(assessment, "Skilled employment") == expected


def test_employment_points_are_capped_at_twenty_combined():
    assessment = calculate_points(
        profile(overseas_skilled_months=120, australian_skilled_months=120)
    )
    assert points_for(assessment, "Skilled employment") == 20
    assert assessment.total_points == sum(item.points for item in assessment.breakdown)


@pytest.mark.parametrize(
    ("subclass", "state_nomination", "family_sponsorship", "expected"),
    [
        (VisaSubclass.SUBCLASS_189, Answer.YES, Answer.YES, 0),
        (VisaSubclass.SUBCLASS_190, Answer.YES, Answer.NO, 5),
        (VisaSubclass.SUBCLASS_190, Answer.NO, Answer.NO, 0),
        (VisaSubclass.SUBCLASS_491, Answer.YES, Answer.NO, 15),
        (VisaSubclass.SUBCLASS_491, Answer.NO, Answer.YES, 15),
        (VisaSubclass.SUBCLASS_491, Answer.NO, Answer.NO, 0),
    ],
)
def test_subclass_nomination_points(subclass, state_nomination, family_sponsorship, expected):
    assessment = calculate_points(
        profile(
            subclass=subclass,
            state_nomination=state_nomination,
            accepted_family_sponsorship=family_sponsorship,
        )
    )
    category = {
        VisaSubclass.SUBCLASS_189: "Nomination or sponsorship",
        VisaSubclass.SUBCLASS_190: "Subclass 190 nomination",
        VisaSubclass.SUBCLASS_491: "Subclass 491 nomination or sponsorship",
    }[subclass]
    assert points_for(assessment, category) == expected


def test_unknown_inputs_remain_unresolved_and_show_potential_upper_estimate():
    assessment = calculate_points(
        profile(
            age_at_invitation=None,
            english_level=EnglishLevel.UNKNOWN,
            overseas_skilled_months=None,
            australian_skilled_months=None,
            qualification=Qualification.UNKNOWN,
            australian_study=Answer.UNKNOWN,
        )
    )

    assert assessment.total_points == 0
    assert assessment.maximum_possible_points > assessment.total_points
    assert "Age" in assessment.unresolved_categories
    assert "English" in assessment.unresolved_categories
    assert "Australian study" in assessment.unresolved_categories


def test_invalid_employment_months_are_rejected():
    with pytest.raises(ValueError, match="between 0 and 120"):
        calculate_points(profile(overseas_skilled_months=121))


def test_invitation_outlook_never_claims_a_probability():
    assessment = calculate_points(
        profile(english_level=EnglishLevel.SUPERIOR, age_at_invitation=32)
    )
    outlook = invitation_outlook(assessment)
    assert "no invitation probability" in outlook
