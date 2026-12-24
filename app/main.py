"""Streamlit entry point for the Australian Immigration Simulator."""

import streamlit as st
from datetime import date

from immigration_sim import get_application_status
from immigration_sim.models import Applicant, MaritalStatus


PROFILE_DIRECTORY = "data/applicant_profiles"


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

    st.subheader("Applicant profile")
    dob = st.date_input(
        "Date of birth",
        value=None,
        min_value=date(1900, 1, 1),
        max_value=date.today(),
    )
    marital_status = st.selectbox(
        "Marital status",
        options=list(MaritalStatus),
        format_func=lambda status: status.value.replace("_", " ").title(),
    )

    if st.button("Create profile"):
        try:
            profile = Applicant(
                date_of_birth=dob,
                marital_status=marital_status,
            )
            st.session_state["applicant_profile"] = profile
            st.success("Applicant profile created in this session.")
            missing = profile.missing_information()
            if missing:
                st.caption(
                    "Missing information: "
                    + ", ".join(field.replace("_", " ") for field in missing)
                )
            st.caption(f"Applicant ID: {profile.applicant_id}")
        except ValueError as error:
            st.error(str(error))


if __name__ == "__main__":
    render_dashboard()
