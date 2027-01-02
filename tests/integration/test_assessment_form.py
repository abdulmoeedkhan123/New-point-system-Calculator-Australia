from pathlib import Path

from streamlit.testing.v1 import AppTest

from immigration_sim.points import (
    Answer,
    EnglishLevel,
    FuturePartnerStatus,
    FutureStateGroup,
    OccupationSkillLevel,
    PartnerQualification,
    Qualification,
    RulesetMode,
    VisaSubclass,
)


def assessment_app():
    app_path = Path(__file__).resolve().parents[2] / "app" / "main.py"
    return AppTest.from_file(app_path).run()


def select(app, key, value):
    next(widget for widget in app.selectbox if widget.key == key).select(value)


def set_number(app, label, value):
    next(widget for widget in app.number_input if widget.label == label).set_value(value)


def test_unanswered_form_preserves_unknowns_and_shows_incomplete_estimate():
    app = assessment_app()

    assert not app.exception
    assert next(widget for widget in app.selectbox if widget.key == "ruleset_mode").value == RulesetMode.CURRENT
    assert next(widget for widget in app.selectbox if widget.key == "subclass").value == VisaSubclass.SUBCLASS_189
    assert all(value.value in ("Not sure", "Not sure / not published") for value in (
        widget.value for widget in app.selectbox
        if widget.key not in ("ruleset_mode", "subclass")
    ))

    app.button[0].click().run(timeout=10)

    assert not app.exception
    assert app.metric[0].label == "Known subtotal (not a total)"
    assert app.metric[0].value == "0"
    assert "Unknown answers are not treated as No" in app.warning[0].value


def test_completed_subclass_190_form_shows_points_and_limited_outlook():
    app = assessment_app()
    select(app, "subclass", VisaSubclass.SUBCLASS_190)
    set_number(app, "Age at the intended invitation date", 32)
    set_number(app, "Current system: eligible overseas skilled work (months in last 10 years)", 120)
    set_number(app, "Current system: eligible Australian skilled work (months in last 10 years)", 120)
    select(app, "english_level", EnglishLevel.SUPERIOR)
    select(app, "qualification", Qualification.BACHELOR)
    select(app, "specialist_education", Answer.NO)
    select(app, "australian_study", Answer.YES)
    select(app, "professional_year", Answer.NO)
    select(app, "community_language", Answer.NO)
    select(app, "regional_study", Answer.NO)
    select(app, "current_partner", PartnerQualification.NO_PARTNER_OR_AUSTRALIAN_PARTNER)
    select(app, "state_nomination", Answer.YES)
    select(app, "family_sponsorship", Answer.NO)
    app.button[0].click().run(timeout=10)

    assert not app.exception
    assert app.metric[0].value == "105"
    assert any("does not guarantee an invitation" in message.value for message in app.info)
    assert any("cannot calculate an invitation probability" in message.value for message in app.info)


def test_future_system_renders_2027_scenario_without_current_invitation_outlook():
    app = assessment_app()
    select(app, "ruleset_mode", RulesetMode.FUTURE_2027)
    select(app, "subclass", VisaSubclass.SUBCLASS_190)
    set_number(app, "Age at the intended invitation date", 32)
    select(app, "english_level", EnglishLevel.SUPERIOR)
    set_number(app, "2027 system: combined non-overlapping eligible work (months in last 10 years)", 24)
    select(app, "occupation_skill_level", OccupationSkillLevel.LEVEL_1)
    select(app, "qualification", Qualification.BACHELOR)
    select(app, "priority_skills", Answer.NO)
    select(app, "australian_study", Answer.NO)
    select(app, "community_language", Answer.NO)
    select(app, "regional_study", Answer.NO)
    select(app, "future_partner_status", FuturePartnerStatus.NO_PARTNER_OR_AUSTRALIAN_PARTNER)
    select(app, "state_nomination", Answer.NO)
    app.button[0].click().run(timeout=10)

    assert not app.exception
    assert any(header.value == "2027-system points" for header in app.subheader)
    assert not any(header.value == "Current-system invitation outlook" for header in app.subheader)
    assert any("no configured invitation pass mark" in message.value for message in app.info)


def test_compare_mode_shows_category_comparison_and_future_limitations():
    app = assessment_app()
    select(app, "ruleset_mode", RulesetMode.COMPARE)
    app.button[0].click().run(timeout=10)

    assert not app.exception
    assert any(header.value == "Current vs 2027 points comparison" for header in app.header)
    assert any(header.value == "Points change by category" for header in app.subheader)
    assert any("State/Territory group assignments are not yet published" in message.value for message in app.info)


def test_pathway_comparison_recalculates_nomination_points_for_all_subclasses():
    app = assessment_app()
    select(app, "ruleset_mode", RulesetMode.COMPARE_PATHWAYS)
    select(app, "state_nomination", Answer.YES)
    select(app, "family_sponsorship", Answer.NO)
    select(app, "future_state_group", FutureStateGroup.GROUP_3)
    app.button[0].click().run(timeout=10)

    assert not app.exception
    assert any(header.value == "Visa pathway comparison" for header in app.header)
    comparison = app.dataframe[0].value
    assert list(comparison["Subclass"]) == ["189", "190", "491"]
    assert list(comparison["Current nomination/sponsorship"]) == ["0", "5", "15"]
    assert list(comparison["2027 nomination/sponsorship"]) == ["0", "15", "15"]
    assert any("Unknown answers remain possible ranges" in item.value for item in app.markdown)


def test_anzsco_code_is_captured_in_session_profile():
    app = assessment_app()
    next(widget for widget in app.text_input if widget.key == "anzsco_code").input(
        "234111"
    )
    app.button[0].click().run(timeout=10)

    assert not app.exception
    profile = app.session_state["applicant_profiles"]["applicant-1"]
    assert profile.anzsco_code == "234111"
