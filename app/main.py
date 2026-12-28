"""Streamlit interface for an Australian skilled migration points estimate."""

from datetime import date

import streamlit as st

from immigration_sim.points import (
    RULES_SOURCE,
    RULES_VERSION,
    Answer,
    ApplicantProfile,
    EnglishLevel,
    PartnerQualification,
    Qualification,
    VisaSubclass,
    calculate_points,
    invitation_outlook,
)


def _enum_selectbox(label: str, options: type[Answer] | type[EnglishLevel] |
                    type[Qualification] | type[PartnerQualification] |
                    type[VisaSubclass], key: str, help_text: str | None = None):
    choices = tuple(options)
    default_index = next(
        (index for index, option in enumerate(choices) if option.value == "Not sure"),
        0,
    )
    return st.selectbox(
        label,
        options=choices,
        index=default_index,
        format_func=lambda option: option.value,
        key=key,
        help=help_text,
    )


def _answer_selectbox(label: str, key: str, help_text: str):
    return _enum_selectbox(label, Answer, key, help_text)


def main() -> None:
    st.set_page_config(
        page_title="Australian Skilled Migration Points",
        page_icon=":australia:",
        layout="wide",
    )
    st.title("Australian Skilled Migration Points Assessment")
    st.write(
        "Answer the questions below to get an explainable, self-reported points "
        "estimate for subclasses 189, 190, or 491."
    )
    st.info(
        "This tool estimates points only. It does not provide migration advice, "
        "verify documents, assess complete visa eligibility, or predict an invitation."
    )

    with st.form("applicant_assessment"):
        st.subheader("Pathway and age")
        pathway = _enum_selectbox(
            "Visa subclass",
            VisaSubclass,
            "subclass",
        )
        age = st.number_input(
            "Age at the intended invitation date",
            min_value=0,
            max_value=120,
            value=None,
            step=1,
            help="Points use age at invitation, not necessarily your age today.",
        )

        st.subheader("English and skilled employment")
        left, right = st.columns(2)
        with left:
            english = _enum_selectbox(
                "English level",
                EnglishLevel,
                "english_level",
                "Choose the level you believe your valid test result meets. "
                "The test type, scores, validity, and competent-English requirement "
                "are not checked by this estimate.",
            )
            overseas_months = st.number_input(
                "Eligible overseas skilled employment in the 10 years before invitation (months)",
                min_value=0,
                max_value=120,
                value=None,
                step=1,
                help="Count only employment in your nominated or closely related skilled occupation.",
            )
        with right:
            australian_months = st.number_input(
                "Eligible Australian skilled employment in the 10 years before invitation (months)",
                min_value=0,
                max_value=120,
                value=None,
                step=1,
                help="Count only employment in your nominated or closely related skilled occupation.",
            )
            st.caption(
                "Employment points are based on qualifying periods and are capped at "
                "20 combined points. Leave unknown periods blank."
            )

        st.subheader("Education and other qualifications")
        qualification = _enum_selectbox(
            "Highest qualifying educational qualification",
            Qualification,
            "qualification",
            "Select one category only. Recognition of overseas qualifications is not verified.",
        )
        left, middle, right = st.columns(3)
        with left:
            specialist_education = _answer_selectbox(
                "Do you meet the specialist education qualification rule?",
                "specialist_education",
                "Only select Yes if you meet the Schedule 6D.7A requirements.",
            )
            australian_study = _answer_selectbox(
                "Do you meet the Australian study requirement?",
                "australian_study",
                "This is a defined regulatory requirement; the app does not verify your course.",
            )
            professional_year = _answer_selectbox(
                "Did you complete a qualifying Australian professional year?",
                "professional_year",
                "The professional year must meet the occupation and timing requirements.",
            )
        with middle:
            community_language = _answer_selectbox(
                "Do you hold a qualifying credentialled community language qualification?",
                "community_language",
                "The qualification must be recognised under the applicable instrument.",
            )
            regional_study = _answer_selectbox(
                "Do you meet all designated regional study requirements?",
                "regional_study",
                "Includes Australian study, regional campus and residence, and no distance education.",
            )
        with right:
            partner = _enum_selectbox(
                "Partner points category",
                PartnerQualification,
                "partner_qualification",
                "The app does not verify partner age, English, occupation, skills assessment, "
                "or visa application details.",
            )

        st.subheader("Nomination or sponsorship")
        state_nomination = _answer_selectbox(
            "For subclass 190/491: do you have State or Territory nomination that has not been withdrawn?",
            "state_nomination",
            "Relevant to subclasses 190 and 491; ignored for subclass 189.",
        )
        accepted_family_sponsorship = _answer_selectbox(
            "For subclass 491: has the Minister accepted your eligible family sponsorship?",
            "family_sponsorship",
            "Relevant only to subclass 491. A proposed or unaccepted sponsorship does not qualify.",
        )

        submitted = st.form_submit_button("Calculate my points", type="primary")

    if not submitted:
        st.caption(
            "No name, passport details, or contact information is required. "
            "Answers are used only for this assessment session."
        )
        return

    profile = ApplicantProfile(
        subclass=pathway,
        age_at_invitation=age,
        english_level=english,
        overseas_skilled_months=overseas_months,
        australian_skilled_months=australian_months,
        qualification=qualification,
        specialist_education=specialist_education,
        australian_study=australian_study,
        professional_year=professional_year,
        credentialled_community_language=community_language,
        regional_study=regional_study,
        partner_qualification=partner,
        state_nomination=state_nomination,
        accepted_family_sponsorship=accepted_family_sponsorship,
    )
    assessment = calculate_points(profile)

    st.divider()
    st.header("Your points estimate")
    st.caption(
        f"Subclass {assessment.subclass.value} · assessed {date.today().isoformat()} · "
        f"rules: {RULES_VERSION}"
    )
    if assessment.unresolved_categories:
        first, second = st.columns(2)
        first.metric("Known points subtotal", assessment.total_points)
        second.metric("Possible upper estimate", assessment.maximum_possible_points)
        st.warning(
            "This assessment is incomplete. Unknown answers are not treated as No; "
            "the upper estimate is a possibility range, not an entitlement."
        )
    else:
        st.metric("Self-reported points estimate", assessment.total_points)

    st.subheader("Category breakdown")
    st.dataframe(
        [
            {
                "Category": line.category,
                "Points": line.points,
                "Potential maximum": line.maximum_points,
                "Rule": line.rule_id,
                "Explanation": line.explanation,
            }
            for line in assessment.breakdown
        ],
        hide_index=True,
        width="stretch",
    )

    st.subheader("Invitation outlook")
    st.info(invitation_outlook(assessment))
    if assessment.subclass == VisaSubclass.SUBCLASS_491:
        st.caption(
            "Subclass 491 is a provisional visa, not permanent residency. "
            "This points estimate does not assess any later permanent-residence pathway."
        )
    st.caption(
        "All applicant and partner information is self-reported. Check current "
        "requirements and obtain qualified advice before acting."
    )

    with st.expander("Rules and sources"):
        st.write(f"Rules used: {RULES_VERSION}")
        st.markdown(f"[Migration Regulations 1994, Schedule 6D]({RULES_SOURCE})")
        st.markdown(
            "[Department of Home Affairs points calculator]"
            "(https://immi.homeaffairs.gov.au/help-support/departmental-forms/online-forms/points-calculator)"
        )


main()
