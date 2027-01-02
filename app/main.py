"""Streamlit interface for comparing Australian skilled migration points tests."""

from dataclasses import replace
from datetime import date
from enum import Enum
import re

import streamlit as st

from immigration_sim.points import (
    FUTURE_ANNOUNCEMENT_SOURCE,
    FUTURE_RULES_SOURCE,
    FUTURE_RULES_VERSION,
    RULES_SOURCE,
    RULES_VERSION,
    Answer,
    ApplicantProfile,
    EnglishLevel,
    FuturePartnerEducation,
    FuturePartnerStatus,
    FutureStateGroup,
    OccupationSkillLevel,
    PartnerQualification,
    PointsAssessment,
    RulesetMode,
    Qualification,
    VisaSubclass,
    calculate_future_points,
    calculate_points,
    compare_points,
    invitation_outlook,
)


def _enum_selectbox(
    label: str,
    options: type[Enum],
    key: str,
    help_text: str | None = None,
):
    choices = tuple(options)
    default_index = next(
        (index for index, option in enumerate(choices) if option.value in ("Not sure", "Not sure / not published")),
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


def _points_range(minimum: int, maximum: int) -> str:
    return str(minimum) if minimum == maximum else f"{minimum}–{maximum}"


def _signed_points_range(minimum: int, maximum: int) -> str:
    if minimum == maximum:
        return f"{minimum:+d}"
    return f"{minimum:+d} to {maximum:+d}"


def _show_assessment(assessment: PointsAssessment, title: str) -> None:
    st.subheader(title)
    st.caption(f"Subclass {assessment.subclass.value} · rules: {assessment.rules_version}")
    first, second = st.columns(2)
    first.metric(
        (
            "Known subtotal (not a total)"
            if assessment.unresolved_categories
            else "Points estimate"
        ),
        (
            str(assessment.total_points)
            if assessment.unresolved_categories
            else _points_range(
                assessment.total_points,
                assessment.maximum_possible_points,
            )
        ),
    )
    second.metric("Assessment date", date.today().isoformat())
    if assessment.unresolved_categories:
        st.warning(
            "This score is incomplete. Unknown answers are not treated as No; "
            "the displayed subtotal is not an entitlement, and maximum possible "
            f"points are {assessment.maximum_possible_points}."
        )
    if any(line.provisional for line in assessment.breakdown):
        st.warning(
            "This result includes a provisional scenario assumption. The required "
            "Government instruments or eligibility details are not yet published."
        )
    st.dataframe(
        [
            {
                "Category": line.category,
                "Points": _points_range(line.points, line.maximum_points),
                "Rule": line.rule_id,
                "Status": (
                    "Unresolved" if line.unresolved else
                    "Provisional scenario" if line.provisional else
                    "Self-reported"
                ),
                "Explanation": line.explanation,
            }
            for line in assessment.breakdown
        ],
        hide_index=True,
        width="stretch",
    )


def _show_comparison(current: PointsAssessment, future: PointsAssessment) -> None:
    st.header("Current vs 2027 points comparison")
    current_column, future_column = st.columns(2)
    with current_column:
        _show_assessment(current, "Current system")
    with future_column:
        _show_assessment(future, "2027 system")

    st.metric(
        "Possible total change (2027 minus current)",
        _signed_points_range(
            future.total_points - current.maximum_possible_points,
            future.maximum_possible_points - current.total_points,
        ),
    )
    st.subheader("Points change by category")
    rows = compare_points(current, future)
    st.dataframe(
        [
            {
                "Category": row.category,
                "Current": _points_range(row.current_minimum, row.current_maximum),
                "2027": _points_range(row.future_minimum, row.future_maximum),
                "Change": _signed_points_range(row.change_minimum, row.change_maximum),
            }
            for row in rows
        ],
        hide_index=True,
        width="stretch",
    )
    st.info(
        "The future table is enacted but does not take effect until 1 July 2027. "
        "The new priority-skills instrument and State/Territory group assignments "
        "are not yet published. The regulations do not set a 2027 pass mark, and "
        "this comparison does not predict invitations or PR outcomes."
    )


def _show_pathway_comparison(profile: ApplicantProfile) -> None:
    st.header("Visa pathway comparison")
    st.caption(f"Current rules: {RULES_VERSION} · 2027 rules: {FUTURE_RULES_VERSION}")
    rows = []
    for subclass in VisaSubclass:
        pathway_profile = replace(profile, subclass=subclass)
        current = calculate_points(pathway_profile)
        future = calculate_future_points(pathway_profile)
        current_nomination = next(
            line
            for line in current.breakdown
            if "nomination" in line.category.lower()
            or "sponsorship" in line.category.lower()
        )
        future_nomination = next(
            line
            for line in future.breakdown
            if "nomination" in line.category.lower()
            or "sponsorship" in line.category.lower()
        )
        rows.append(
            {
                "Subclass": subclass.value,
                "Current points": _points_range(
                    current.total_points,
                    current.maximum_possible_points,
                ),
                "Current nomination/sponsorship": _points_range(
                    current_nomination.points,
                    current_nomination.maximum_points,
                ),
                "2027 points": _points_range(
                    future.total_points,
                    future.maximum_possible_points,
                ),
                "2027 nomination/sponsorship": _points_range(
                    future_nomination.points,
                    future_nomination.maximum_points,
                ),
                "2027 change": _signed_points_range(
                    future.total_points - current.maximum_possible_points,
                    future.maximum_possible_points - current.total_points,
                ),
            }
        )

    st.write(
        "Each row uses the same self-reported applicant answers, recalculated for "
        "that subclass. Unknown answers remain possible ranges."
    )
    st.dataframe(rows, hide_index=True, width="stretch")
    st.info(
        "Nomination and sponsorship conditions differ by subclass and are not verified. "
        "The 2027 nomination values are scenarios because State/Territory group "
        "assignments remain unpublished. Points do not establish visa eligibility or "
        "guarantee an invitation."
    )


def main() -> None:
    st.set_page_config(
        page_title="Australian Skilled Migration Points",
        page_icon=":australia:",
        layout="wide",
    )
    st.title("Australian Skilled Migration Points Assessment")
    st.write(
        "Calculate with the current system, explore the enacted 2027 test, or "
        "compare systems and visa pathways using the same applicant information."
    )
    if "applicant_profiles" not in st.session_state:
        st.session_state["applicant_profiles"] = {}
    st.info(
        "This tool provides a self-reported points estimate only. It does not "
        "verify documents, assess complete visa eligibility, or predict an invitation."
    )

    with st.form("applicant_assessment"):
        mode = _enum_selectbox("Assessment mode", RulesetMode, "ruleset_mode")
        anzsco_code = st.text_input(
            "ANZSCO occupation code",
            key="anzsco_code",
            max_chars=6,
            placeholder="e.g. 261313",
            help=(
                "Enter the nominated six-digit ANZSCO code. Invitation outcomes, "
                "occupation ceilings, skills shortages, and selection priorities "
                "vary by occupation."
            ),
        ).strip()
        if mode == RulesetMode.COMPARE_PATHWAYS:
            pathway = VisaSubclass.SUBCLASS_189
            st.caption("All three subclasses will be compared using the same answers.")
        else:
            pathway = _enum_selectbox("Visa subclass", VisaSubclass, "subclass")

        st.subheader("Age and English")
        left, right = st.columns(2)
        with left:
            age = st.number_input(
                "Age at the intended invitation date",
                min_value=0,
                max_value=120,
                value=None,
                step=1,
                help="Both systems assess age at invitation.",
            )
        with right:
            english = _enum_selectbox(
                "Your English level",
                EnglishLevel,
                "english_level",
                "Choose the level you believe your valid test result meets. Test type, "
                "scores, validity and the separate English requirement are not verified.",
            )

        st.subheader("Skilled employment")
        left, right = st.columns(2)
        with left:
            overseas_months = st.number_input(
                "Current system: eligible overseas skilled work (months in last 10 years)",
                min_value=0,
                max_value=120,
                value=None,
                step=1,
                help="Nominated or closely related skilled occupation.",
            )
            australian_months = st.number_input(
                "Current system: eligible Australian skilled work (months in last 10 years)",
                min_value=0,
                max_value=120,
                value=None,
                step=1,
                help="Nominated or closely related skilled occupation.",
            )
        with right:
            future_months = st.number_input(
                "2027 system: combined non-overlapping eligible work (months in last 10 years)",
                min_value=0,
                max_value=120,
                value=None,
                step=1,
                help="Count Australian and overseas work together, without double-counting "
                "overlapping periods.",
            )
            skill_level = _enum_selectbox(
                "2027 system: nominated/closely related occupation skill level",
                OccupationSkillLevel,
                "occupation_skill_level",
                "The new table awards work points only for ANZSCO Skill Level 1 or 2.",
            )

        st.subheader("Education and other factors")
        qualification = _enum_selectbox(
            "Highest qualifying education",
            Qualification,
            "qualification",
            "Choose one category. Qualification recognition and evidence are not verified.",
        )
        col1, col2, col3 = st.columns(3)
        with col1:
            specialist_education = _answer_selectbox(
                "Current system: specialist education qualification?",
                "specialist_education",
                "Only select Yes if you meet the Schedule 6D.7A requirements.",
            )
            australian_study = _answer_selectbox(
                "Do you meet the Australian study requirement?",
                "australian_study",
                "The course and eligibility conditions are not verified.",
            )
            professional_year = _answer_selectbox(
                "Current system: qualifying Australian professional year?",
                "professional_year",
                "The 2027 points table removes Professional Year points.",
            )
        with col2:
            community_language = _answer_selectbox(
                "Qualifying credentialled community language?",
                "community_language",
                "The qualification must be recognised under the applicable instrument.",
            )
            regional_study = _answer_selectbox(
                "Do you meet all regional study requirements?",
                "regional_study",
                "The 2027 table retains this only for subclasses 190 and 491.",
            )
            current_partner = _enum_selectbox(
                "Current system: partner points category",
                PartnerQualification,
                "current_partner",
                "Partner details and evidence are not verified.",
            )
        with col3:
            priority_skills = _answer_selectbox(
                "2027 system: do you expect to meet the priority-skills requirement?",
                "priority_skills",
                "A Yes is a provisional scenario using the centrally configured "
                "priority-skills award. The detailed occupation and eligibility "
                "instrument has not been published.",
            )
            future_partner_status = _enum_selectbox(
                "2027 system: partner eligibility",
                FuturePartnerStatus,
                "future_partner_status",
                "A qualifying partner must apply for the same subclass, be under 45, and "
                "not be an Australian citizen or permanent resident.",
            )
            future_partner_education = _enum_selectbox(
                "2027 system: partner education",
                FuturePartnerEducation,
                "future_partner_education",
            )
            future_partner_english = _enum_selectbox(
                "2027 system: partner English",
                EnglishLevel,
                "English points depend on the partner's level and education.",
            )

        st.subheader("Nomination and sponsorship")
        left, right = st.columns(2)
        with left:
            state_nomination = _answer_selectbox(
                "Do you have State or Territory nomination that has not been withdrawn?",
                "state_nomination",
                "The current test has fixed subclass points; the 2027 system uses State/Territory groups.",
            )
            family_sponsorship = _answer_selectbox(
                "For subclass 491: do you have qualifying family sponsorship?",
                "family_sponsorship",
                "For the current test, select Yes only if the Minister accepted the sponsorship. "
                "The future rule's conditions are not fully configured.",
            )
        with right:
            future_state_group = _enum_selectbox(
                "2027 system: assumed State/Territory group",
                FutureStateGroup,
                "future_state_group",
                "Future nomination/sponsorship points are 5–25. Official State/Territory "
                "group assignments have not yet been published; any selected group is a scenario.",
            )
            st.caption(
                "2027-only inputs are ignored in current-only mode. Leave unknown answers "
                "as “Not sure” to see an incomplete score range."
            )

        submitted = st.form_submit_button("Calculate and compare", type="primary")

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
        partner_qualification=current_partner,
        state_nomination=state_nomination,
        accepted_family_sponsorship=family_sponsorship,
        future_skilled_months=future_months,
        occupation_skill_level=skill_level,
        priority_skills=priority_skills,
        future_partner_status=future_partner_status,
        future_partner_education=future_partner_education,
        future_partner_english=future_partner_english,
        future_state_group=future_state_group,
        anzsco_code=anzsco_code or None,
    )
    if profile.anzsco_code is not None and re.fullmatch(
        r"\d{6}", profile.anzsco_code
    ) is None:
        st.error("ANZSCO code must contain exactly six digits.")
        return
    st.session_state["applicant_profiles"]["applicant-1"] = profile
    st.session_state["last_ruleset_mode"] = mode

    st.divider()
    if mode == RulesetMode.CURRENT:
        current = calculate_points(profile)
        _show_assessment(current, "Current-system points")
        st.subheader("Current-system invitation outlook")
        st.info(invitation_outlook(current))
        st.caption(
            "The current points table applies to relevant applications made before "
            "1 July 2027, subject to the transition rules."
        )
    elif mode == RulesetMode.FUTURE_2027:
        future = calculate_future_points(profile)
        _show_assessment(future, "2027-system points")
        st.info(
            "This points table takes effect on 1 July 2027. It has no configured "
            "invitation pass mark or invitation-probability estimate. The priority-skills "
            "requirements and State/Territory groups remain unpublished."
        )
    elif mode == RulesetMode.COMPARE_PATHWAYS:
        _show_pathway_comparison(profile)
    else:
        current = calculate_points(profile)
        future = calculate_future_points(profile)
        _show_comparison(current, future)

    with st.expander("Rules, dates, and official sources"):
        st.markdown(f"[Current Schedule 6D]({RULES_SOURCE})")
        st.markdown(f"[Enacted 2027 reform instrument]({FUTURE_RULES_SOURCE})")
        st.markdown(f"[Department of Home Affairs 2027 announcement]({FUTURE_ANNOUNCEMENT_SOURCE})")
        st.write(
            "The new Schedule 6D applies to visa applications made on or after "
            "1 July 2027. SkillSelect EOI updates for the new test are expected "
            "from 2 April 2027."
        )


main()
