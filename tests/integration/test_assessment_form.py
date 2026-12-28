from pathlib import Path

from streamlit.testing.v1 import AppTest

from immigration_sim.points import (
    Answer,
    EnglishLevel,
    PartnerQualification,
    Qualification,
    VisaSubclass,
)


def assessment_app():
    app_path = Path(__file__).resolve().parents[2] / "app" / "main.py"
    return AppTest.from_file(app_path).run()


def test_unanswered_form_preserves_unknowns_and_shows_incomplete_estimate():
    app = assessment_app()

    assert not app.exception
    assert app.selectbox[0].value == VisaSubclass.SUBCLASS_189
    assert all(
        box.value.value == "Not sure"
        for box in app.selectbox[1:]
    )

    app.button[0].click().run()

    assert not app.exception
    assert [(metric.label, metric.value) for metric in app.metric] == [
        ("Known points subtotal", "0"),
        ("Possible upper estimate", "130"),
    ]
    assert "Unknown answers are not treated as No" in app.warning[0].value


def test_completed_subclass_190_form_shows_points_and_limited_outlook():
    app = assessment_app()
    app.selectbox[0].select(VisaSubclass.SUBCLASS_190)
    app.number_input[0].set_value(32)
    app.number_input[1].set_value(120)
    app.number_input[2].set_value(120)
    app.selectbox[1].select(EnglishLevel.SUPERIOR)
    app.selectbox[2].select(Qualification.BACHELOR)
    app.selectbox[3].select(Answer.NO)
    app.selectbox[4].select(Answer.YES)
    app.selectbox[5].select(Answer.NO)
    app.selectbox[6].select(Answer.NO)
    app.selectbox[7].select(Answer.NO)
    app.selectbox[8].select(PartnerQualification.NO_PARTNER_OR_AUSTRALIAN_PARTNER)
    app.selectbox[9].select(Answer.YES)
    app.button[0].click().run()

    assert not app.exception
    assert [(metric.label, metric.value) for metric in app.metric] == [
        ("Self-reported points estimate", "105")
    ]
    assert "does not guarantee an invitation" in app.info[-1].value
    assert "cannot calculate an invitation probability" in app.info[-1].value
