from pathlib import Path

from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[2] / "app" / "main.py"


def test_incomplete_profile_can_be_saved_without_showing_a_total() -> None:
    app = AppTest.from_file(str(APP_PATH)).run()

    app.form_submit_button[0].click().run()

    assert not app.exception
    assert list(app.session_state["applicant_profiles"]) == ["applicant-1"]
    assert app.metric[0].label == "Known subtotal (not a total)"
    assert app.metric[0].value == "0"
