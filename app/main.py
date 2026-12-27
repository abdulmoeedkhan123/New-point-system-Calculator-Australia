"""Streamlit entry point for the Australian Immigration Simulator."""

from dataclasses import replace
from datetime import date

import streamlit as st

from immigration_sim import (
    ApplicantProfile,
    ApplicantValidationError,
    EducationLevel,
    EnglishProficiency,
    EnglishTestResult,
    EnglishTestType,
    EmploymentHistory,
    PartnerProfile,
    PartnerStatus,
    Qualification,
    calculate_age_points,
    calculate_english_points,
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

    if "applicant_profiles" not in st.session_state:
        st.session_state["applicant_profiles"] = {}

    application_date = st.date_input(
        "Visa application date for rules",
        value=date.today(),
        help=(
            "Select the intended visa application date. Age points use age at "
            "invitation; the application date selects the applicable rule set."
        ),
    )

    profile_ids = list(st.session_state["applicant_profiles"])
    profile_options = ["New profile", *profile_ids]
    selected_profile_id = st.selectbox("Profile to edit", profile_options)
    saved_profile = (
        st.session_state["applicant_profiles"].get(selected_profile_id)
        if selected_profile_id != "New profile"
        else None
    )

    if saved_profile:
        default_applicant_id = saved_profile.applicant_id
        default_age = saved_profile.age
        default_partner_status = saved_profile.partner_status
        default_education_level = saved_profile.education_level
        default_test_type = saved_profile.english_test.test_type
        default_english_proficiency = saved_profile.english_test.proficiency
        default_english_score = saved_profile.english_test.overall_score
        default_overseas = saved_profile.employment.overseas_years
        default_australian = saved_profile.employment.australian_years
        default_occupation = saved_profile.occupation_code or ""
        default_qualification = saved_profile.qualification
        default_partner = saved_profile.partner
    else:
        default_applicant_id = "applicant-1"
        default_age = None
        default_partner_status = PartnerStatus.UNKNOWN
        default_education_level = EducationLevel.UNKNOWN
        default_test_type = EnglishTestType.UNKNOWN
        default_english_proficiency = EnglishProficiency.UNKNOWN
        default_english_score = None
        default_overseas = 0.0
        default_australian = 0.0
        default_occupation = ""
        default_qualification = Qualification()
        default_partner = PartnerProfile()

    with st.form("applicant_profile"):
        applicant_id = st.text_input("Profile ID", value=default_applicant_id)
        age = st.number_input(
            "Age at expected invitation",
            min_value=18,
            max_value=120,
            value=default_age,
            step=1,
        )
        partner_status = st.selectbox(
            "Partner status",
            options=list(PartnerStatus),
            index=list(PartnerStatus).index(default_partner_status),
            format_func=lambda value: value.value.replace("_", " ").title(),
        )
        partner_competent_english = st.selectbox(
            "Partner competent English",
            options=["Unknown", "Yes", "No"],
            index=(
                0
                if default_partner.competent_english is None
                else 1 if default_partner.competent_english else 2
            ),
        )
        partner_skilled = st.selectbox(
            "Partner has eligible skills",
            options=["Unknown", "Yes", "No"],
            index=(
                0
                if default_partner.skilled is None
                else 1 if default_partner.skilled else 2
            ),
        )
        education_level = st.selectbox(
            "Highest qualification",
            options=list(EducationLevel),
            index=list(EducationLevel).index(default_education_level),
            format_func=lambda value: value.value.replace("_", " ").title(),
        )
        australian_qualification = st.selectbox(
            "Australian qualification",
            options=["Unknown", "Yes", "No"],
            index=(
                0
                if default_qualification.australian is None
                else 1 if default_qualification.australian else 2
            ),
        )
        specialist_education = st.selectbox(
            "Specialist education",
            options=["Unknown", "Yes", "No"],
            index=(
                0
                if default_qualification.specialist_education is None
                else 1 if default_qualification.specialist_education else 2
            ),
        )
        regional_study = st.selectbox(
            "Regional study",
            options=["Unknown", "Yes", "No"],
            index=(
                0
                if default_qualification.regional_study is None
                else 1 if default_qualification.regional_study else 2
            ),
        )
        test_type = st.selectbox(
            "English test",
            options=list(EnglishTestType),
            index=list(EnglishTestType).index(default_test_type),
            format_func=lambda value: value.value.upper(),
        )
        english_proficiency = st.selectbox(
            "Verified English proficiency level",
            options=list(EnglishProficiency),
            index=list(EnglishProficiency).index(default_english_proficiency),
            format_func=lambda value: value.value.title(),
        )
        english_score = st.number_input(
            "English overall score",
            min_value=0.0,
            max_value=10.0,
            value=default_english_score,
            step=0.5,
        )
        english_columns = st.columns(4)
        with english_columns[0]:
            listening_score = st.number_input(
                "Listening",
                min_value=0.0,
                max_value=10.0,
                value=(
                    saved_profile.english_test.listening_score
                    if saved_profile and saved_profile.english_test.listening_score is not None
                    else None
                ),
                step=0.5,
            )
        with english_columns[1]:
            reading_score = st.number_input(
                "Reading",
                min_value=0.0,
                max_value=10.0,
                value=(
                    saved_profile.english_test.reading_score
                    if saved_profile and saved_profile.english_test.reading_score is not None
                    else None
                ),
                step=0.5,
            )
        with english_columns[2]:
            writing_score = st.number_input(
                "Writing",
                min_value=0.0,
                max_value=10.0,
                value=(
                    saved_profile.english_test.writing_score
                    if saved_profile and saved_profile.english_test.writing_score is not None
                    else None
                ),
                step=0.5,
            )
        with english_columns[3]:
            speaking_score = st.number_input(
                "Speaking",
                min_value=0.0,
                max_value=10.0,
                value=(
                    saved_profile.english_test.speaking_score
                    if saved_profile and saved_profile.english_test.speaking_score is not None
                    else None
                ),
                step=0.5,
            )
        overseas_years = st.number_input(
            "Overseas skilled employment (years)",
            min_value=0.0,
            value=default_overseas,
            step=0.5,
        )
        australian_years = st.number_input(
            "Australian skilled employment (years)",
            min_value=0.0,
            value=default_australian,
            step=0.5,
        )
        occupation_code = st.text_input("ANZSCO code", value=default_occupation)
        submitted = st.form_submit_button("Save profile")

    if submitted:
        def optional_answer(answer: str) -> bool | None:
            return {"Yes": True, "No": False}.get(answer)

        profile = ApplicantProfile(
            applicant_id=applicant_id,
            age=int(age) if age is not None else None,
            partner_status=partner_status,
            partner=PartnerProfile(
                status=partner_status,
                competent_english=optional_answer(partner_competent_english),
                skilled=optional_answer(partner_skilled),
            ),
            education_level=education_level,
            qualification=Qualification(
                level=education_level,
                australian=optional_answer(australian_qualification),
                specialist_education=optional_answer(specialist_education),
                regional_study=optional_answer(regional_study),
            ),
            english_test=EnglishTestResult(
                test_type=test_type,
                proficiency=english_proficiency,
                overall_score=float(english_score) if english_score is not None else None,
                listening_score=(
                    float(listening_score) if listening_score is not None else None
                ),
                reading_score=float(reading_score) if reading_score is not None else None,
                writing_score=float(writing_score) if writing_score is not None else None,
                speaking_score=(
                    float(speaking_score) if speaking_score is not None else None
                ),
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
            st.session_state["applicant_profiles"][profile.applicant_id] = profile
            st.success("Profile saved for this session.")

    if selected_profile_id != "New profile" and saved_profile:
        if st.button("Duplicate profile"):
            duplicate_id = f"{saved_profile.applicant_id}-copy"
            counter = 2
            while duplicate_id in st.session_state["applicant_profiles"]:
                duplicate_id = f"{saved_profile.applicant_id}-copy-{counter}"
                counter += 1
            duplicate = replace(saved_profile, applicant_id=duplicate_id)
            st.session_state["applicant_profiles"][duplicate_id] = duplicate
            st.success(f"Duplicated as {duplicate_id}.")
        st.subheader("Saved profile")
        st.json(saved_profile.to_dict())
        if st.button("Calculate age points"):
            age_result = calculate_age_points(saved_profile, application_date)
            st.subheader("Verified age points")
            st.metric("Age points", age_result.points if age_result.points is not None else "Unknown")
            st.write(age_result.explanation)
            st.caption(
                f"Rules: {age_result.rules_version} | "
                f"Rule: {age_result.rule_id or 'not applicable'}"
            )
            st.markdown(f"[Official source]({age_result.source_url})")
            english_result = calculate_english_points(saved_profile, application_date)
            st.subheader("Verified English points")
            st.metric(
                "English points",
                english_result.points if english_result.points is not None else "Unknown",
            )
            st.write(english_result.explanation)
            st.caption(
                f"Rules: {english_result.rules_version} | "
                f"Rule: {english_result.rule_id or 'not applicable'}"
            )
            st.markdown(f"[Official source]({english_result.source_url})")

    if submitted:
        try:
            profile.validate()
        except ApplicantValidationError:
            pass
        else:
            age_result = calculate_age_points(profile, application_date)
            st.subheader("Verified age points")
            st.metric("Age points", age_result.points if age_result.points is not None else "Unknown")
            st.write(age_result.explanation)
            st.caption(
                f"Rules: {age_result.rules_version} | "
                f"Rule: {age_result.rule_id or 'not applicable'}"
            )
            st.markdown(f"[Official source]({age_result.source_url})")
            english_result = calculate_english_points(profile, application_date)
            st.subheader("Verified English points")
            st.metric(
                "English points",
                english_result.points if english_result.points is not None else "Unknown",
            )
            st.write(english_result.explanation)
            st.caption(
                f"Rules: {english_result.rules_version} | "
                f"Rule: {english_result.rule_id or 'not applicable'}"
            )
            st.markdown(f"[Official source]({english_result.source_url})")

    st.warning(
        "Only the age and English points categories are implemented. This is not a total "
        "points score or a visa eligibility assessment, and it does not predict "
        "an invitation or constitute migration advice."
    )


if __name__ == "__main__":
    render_dashboard()
