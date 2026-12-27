"""Streamlit entry point for the Australian Immigration Simulator."""

import streamlit as st

from immigration_sim import (
    ApplicantProfile,
    ApplicantValidationError,
    EducationLevel,
    EnglishTestResult,
    EnglishTestType,
    EmploymentHistory,
    PartnerStatus,
    get_application_status,
)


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

    st.subheader("Applicant profile")
    st.caption(
        "Enter profile information for scenario planning. This form does not award "
        "points or determine visa eligibility."
    )

    with st.form("applicant_profile"):
        applicant_id = st.text_input("Profile ID", value="applicant-1")
        age = st.number_input("Age", min_value=18, max_value=120, value=None, step=1)
        partner_status = st.selectbox(
            "Partner status",
            options=list(PartnerStatus),
            format_func=lambda value: value.value.replace("_", " ").title(),
        )
        education_level = st.selectbox(
            "Highest qualification",
            options=list(EducationLevel),
            format_func=lambda value: value.value.replace("_", " ").title(),
        )
        test_type = st.selectbox(
            "English test",
            options=list(EnglishTestType),
            format_func=lambda value: value.value.upper(),
        )
        english_score = st.number_input(
            "English overall score",
            min_value=0.0,
            max_value=10.0,
            value=None,
            step=0.5,
        )
        overseas_years = st.number_input(
            "Overseas skilled employment (years)",
            min_value=0.0,
            value=0.0,
            step=0.5,
        )
        australian_years = st.number_input(
            "Australian skilled employment (years)",
            min_value=0.0,
            value=0.0,
            step=0.5,
        )
        occupation_code = st.text_input("ANZSCO code", value="")
        submitted = st.form_submit_button("Save profile")

    if submitted:
        profile = ApplicantProfile(
            applicant_id=applicant_id,
            age=int(age) if age is not None else None,
            partner_status=partner_status,
            education_level=education_level,
            english_test=EnglishTestResult(
                test_type=test_type,
                overall_score=float(english_score) if english_score is not None else None,
            ),
            employment=EmploymentHistory(
                overseas_years=float(overseas_years),
                australian_years=float(australian_years),
            ),
            occupation_code=occupation_code.strip() or None,
            visa_subclasses=("189", "190", "491"),
        )

        try:
            profile.validate()
        except ApplicantValidationError as error:
            st.error(str(error))
        else:
            st.session_state["applicant_profile"] = profile
            st.success("Profile saved for this session.")

    saved_profile = st.session_state.get("applicant_profile")
    if saved_profile:
        st.subheader("Saved profile")
        st.json(saved_profile.to_dict())

    st.warning(
        "The points calculator and migration-rule engine are not implemented yet. "
        "No result on this page constitutes migration advice or predicts an outcome."
    )


if __name__ == "__main__":
    render_dashboard()
