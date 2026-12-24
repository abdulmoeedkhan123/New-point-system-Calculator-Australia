"""Streamlit entry point for the Australian Immigration Simulator."""

import streamlit as st

from immigration_sim import get_application_status


def render_dashboard() -> None:
    """Render the initial application landing page."""
    status = get_application_status()

    st.set_page_config(
        page_title=status["name"],
        page_icon=":australia:",
        layout="wide",
    )

    st.title(status["name"])
    st.caption("Independent informational and analytical tool")

    st.success("Application foundation is running.")

    st.subheader("Development status")
    st.write(
        f"**Status:** {status['status']}  \n"
        f"**Package version:** {status['package_version']}"
    )

    st.info(
        "The points calculator and migration-rule engine are not implemented yet. "
        "This foundation does not provide migration advice or predict visa outcomes."
    )


if __name__ == "__main__":
    render_dashboard()
