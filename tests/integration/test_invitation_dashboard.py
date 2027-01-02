from pathlib import Path

from streamlit.testing.v1 import AppTest


PAGE = (
    Path(__file__).resolve().parents[2]
    / "app"
    / "pages"
    / "2_Invitation_Analytics.py"
)


def test_invitation_dashboard_renders_bi_metrics_and_charts() -> None:
    app = AppTest.from_file(str(PAGE)).run()

    assert not app.exception
    assert any(metric.label == "Published invitations" for metric in app.metric)
    assert any(header.value == "Invitation volume" for header in app.header)
    assert any(header.value == "Occupation and ANZSCO analytics" for header in app.header)
    assert len(app.dataframe) >= 2


def test_invitation_dashboard_handles_cleared_filters() -> None:
    app = AppTest.from_file(str(PAGE)).run()
    app.multiselect[0].set_value([]).run()

    assert not app.exception
    assert any(
        "Select at least one year and one subclass" in item.value
        for item in app.info
    )
