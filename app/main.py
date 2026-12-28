"""Streamlit entry point for the Australian Immigration Simulator."""

<<<<<<< HEAD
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
    calculate_points_assessment,
    get_application_status,
    get_chat_help_response,
    parse_chat_answer,
)

UNKNOWN_YES_NO = ("Unknown", "Yes", "No")


CHAT_FIELDS = (
    ("applicant_id", "What profile name or identifier should I use?"),
    ("age", "How old will the applicant be around the time of invitation?"),
    ("partner_status", "Would you like to share the applicant's partner situation?"),
    ("education_level", "What is the applicant's highest qualification? A short description is fine."),
    ("test_type", "Has the applicant taken an English test? If so, which one?"),
    (
        "english_scores",
        "What overall score (if reported) and each module score (listening, reading, writing, speaking) did you get? "
        "For example: overall 8, listening 8.5, reading 8, writing 7.5, speaking 8. "
        "For a points result, include the test date and whether it was at a secure test centre.",
    ),
    ("overseas_years", "About how many years of skilled work experience were outside Australia?"),
    ("australian_years", "About how many years of skilled work experience were in Australia?"),
    ("occupation_code", "If known, what is the applicant's 6-digit ANZSCO occupation code?"),
)


def _optional_answer(answer: str) -> bool | None:
    return {"Yes": True, "No": False}.get(answer)


def _parse_test_score(value: str) -> float | str | None:
    """Parse a numeric test score or an OET grade, preserving blank values."""
    value = value.strip()
    if not value:
        return None
    if value.upper() in {"A", "B", "C", "D", "E"}:
        return value.upper()
    try:
        return float(value)
    except ValueError:
        return None


def _parse_overall_score(value: str) -> float | None:
    value = value.strip()
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def _render_points_assessment(
    profile: ApplicantProfile,
    subclass: str,
    application_date: date,
    invitation_date: date,
) -> None:
    """Show the category-level result without disguising incomplete inputs."""
    assessment = calculate_points_assessment(
        profile,
        subclass,
        application_date,
        invitation_date,
    )
    st.subheader(f"Subclass {subclass} points assessment")
    st.caption(
        f"Rules: {assessment.rules_version} | "
        f"Application date: {assessment.application_date.isoformat()} | "
        f"Invitation date: {assessment.invitation_date.isoformat()}"
    )
    if assessment.total_points is None:
        st.metric("Known subtotal (not a total)", assessment.known_points)
        st.warning(
            "The total is incomplete because one or more applicable categories "
            "still have unknown information."
        )
    else:
        st.metric("Calculated points total", assessment.total_points)

    st.dataframe(
        [
            {
                "Category": item.category.replace("_", " ").title(),
                "Points": str(item.points) if item.points is not None else "Unknown",
                "Status": item.status.replace("_", " ").title(),
                "Explanation": item.explanation,
            }
            for item in assessment.categories
        ],
        hide_index=True,
        width="stretch",
    )
    with st.expander("Rule sources and details"):
        for item in assessment.categories:
            st.markdown(
                f"**{item.category.replace('_', ' ').title()}** — "
                f"{', '.join(item.rule_ids) if item.rule_ids else 'No rule item'}"
            )
            st.write(item.explanation)
            st.markdown(f"[Official source]({item.source_url})")
    st.caption(
        "This result is based on applicant-entered information. It is not a "
        "visa eligibility decision, invitation prediction, or migration advice."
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
        "Enter profile information for a category-by-category points assessment. "
        "Unknown answers are shown as incomplete rather than treated as zero."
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
    invitation_date = st.date_input(
        "Expected invitation date",
        value=date.today(),
        help=(
            "Age and English test validity are evaluated against the expected "
            "invitation date. The application date selects the applicable points-test version."
        ),
    )
    subclass = st.selectbox(
        "Visa subclass to assess",
        options=("189", "190", "491"),
        format_func=lambda value: {
            "189": "189 — Skilled Independent",
            "190": "190 — Skilled Nominated",
            "491": "491 — Skilled Work Regional",
        }[value],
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
        default_overseas = None
        default_australian = None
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
            options=UNKNOWN_YES_NO,
            index=(
                0
                if default_partner.competent_english is None
                else 1 if default_partner.competent_english else 2
            ),
        )
        partner_skilled = st.selectbox(
            "Partner has a suitable skills assessment in a nominated occupation",
            options=UNKNOWN_YES_NO,
            index=(
                0
                if default_partner.skilled is None
                else 1 if default_partner.skilled else 2
            ),
        )
        partner_age = st.number_input(
            "Partner age at expected invitation",
            min_value=18,
            max_value=120,
            value=default_partner.age,
            step=1,
        )
        partner_same_subclass = st.selectbox(
            "Partner applies for the same subclass",
            options=UNKNOWN_YES_NO,
            index=(
                0
                if default_partner.same_subclass_applicant is None
                else 1 if default_partner.same_subclass_applicant else 2
            ),
        )
        partner_australian = st.selectbox(
            "Partner is an Australian citizen or permanent resident",
            options=UNKNOWN_YES_NO,
            index=(
                0
                if default_partner.australian_citizen_or_pr is None
                else 1 if default_partner.australian_citizen_or_pr else 2
            ),
        )
        partner_qualification = st.selectbox(
            "Partner's highest qualification",
            options=list(EducationLevel),
            index=list(EducationLevel).index(default_partner.qualification),
            format_func=lambda value: value.value.replace("_", " ").title(),
        )
        partner_qualification_australian = st.selectbox(
            "Partner's qualification was awarded in Australia",
            options=UNKNOWN_YES_NO,
            index=(
                0
                if default_partner.qualification_australian is None
                else 1 if default_partner.qualification_australian else 2
            ),
        )
        partner_qualification_recognised = st.selectbox(
            "Partner's overseas qualification is of a recognised standard",
            options=UNKNOWN_YES_NO,
            index=(
                0
                if default_partner.recognised_standard is None
                else 1 if default_partner.recognised_standard else 2
            ),
        )
        partner_english_proficiency = st.selectbox(
            "Partner's English proficiency (if evidenced)",
            options=list(EnglishProficiency),
            index=list(EnglishProficiency).index(default_partner.english_proficiency),
            format_func=lambda value: value.value.title(),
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
            "Meets the regional study points conditions (Australian study, regional campus and residence)",
            options=["Unknown", "Yes", "No"],
            index=(
                0
                if default_qualification.regional_study is None
                else 1 if default_qualification.regional_study else 2
            ),
        )
        qualification_recognised = st.selectbox(
            "Overseas qualification is of a recognised standard",
            options=UNKNOWN_YES_NO,
            index=(
                0
                if default_qualification.recognised_standard is None
                else 1 if default_qualification.recognised_standard else 2
            ),
        )
        trade_qualification = st.selectbox(
            "Qualifying trade qualification",
            options=UNKNOWN_YES_NO,
            index=(
                0
                if default_qualification.trade_qualification is None
                else 1 if default_qualification.trade_qualification else 2
            ),
        )
        assessing_authority_suitable = st.selectbox(
            "Assessing authority recognises a qualification or award as suitable",
            options=UNKNOWN_YES_NO,
            index=(
                0
                if default_qualification.assessing_authority_suitable is None
                else 1
                if default_qualification.assessing_authority_suitable
                else 2
            ),
        )
        australian_study = st.selectbox(
            "Meets the Australian study requirement",
            options=UNKNOWN_YES_NO,
            index=(
                0
                if default_qualification.australian_study_requirement is None
                else 1
                if default_qualification.australian_study_requirement
                else 2
            ),
        )
        professional_year = st.selectbox(
            "Completed a qualifying Australian Professional Year",
            options=UNKNOWN_YES_NO,
            index=(
                0
                if default_qualification.professional_year is None
                else 1
                if default_qualification.professional_year
                else 2
            ),
        )
        community_language = st.selectbox(
            "Has a credentialled community language qualification",
            options=UNKNOWN_YES_NO,
            index=(
                0
                if default_qualification.credentialled_community_language is None
                else 1
                if default_qualification.credentialled_community_language
                else 2
            ),
        )
        priority_skills = st.selectbox(
            "Meets the official priority-skills requirement (reformed rules)",
            options=UNKNOWN_YES_NO,
            index=(
                0
                if default_qualification.priority_skills_met is None
                else 1
                if default_qualification.priority_skills_met
                else 2
            ),
        )
        test_type = st.selectbox(
            "English test",
            options=list(EnglishTestType),
            index=list(EnglishTestType).index(default_test_type),
            format_func=lambda value: value.value.upper(),
        )
        st.caption(
            "Enter each component exactly as shown on the test report. OET accepts "
            "grades such as B; other tests use their numeric component scores."
        )
        test_date = st.date_input(
            "English test date",
            value=(
                saved_profile.english_test.test_date
                if saved_profile and saved_profile.english_test.test_date
                else None
            ),
        )
        overall_score = st.text_input(
            "Overall test score (if reported)",
            value=(
                str(saved_profile.english_test.overall_score)
                if saved_profile and saved_profile.english_test.overall_score is not None
                else ""
            ),
        )
        test_center = st.selectbox(
            "Taken at a secure test centre",
            options=UNKNOWN_YES_NO,
            index=(
                0
                if not saved_profile or saved_profile.english_test.at_test_center is None
                else 1 if saved_profile.english_test.at_test_center else 2
            ),
        )
        toefl_for_australia = st.selectbox(
            "TOEFL registered under 'Taking TOEFL for Australia' (if applicable)",
            options=UNKNOWN_YES_NO,
            index=(
                0
                if not saved_profile
                or saved_profile.english_test.toefl_for_australia is None
                else 1 if saved_profile.english_test.toefl_for_australia else 2
            ),
        )
        cambridge_paper_based = st.selectbox(
            "Cambridge C1 Advanced was paper-based (if applicable)",
            options=UNKNOWN_YES_NO,
            index=(
                0
                if not saved_profile
                or saved_profile.english_test.cambridge_paper_based is None
                else 1 if saved_profile.english_test.cambridge_paper_based else 2
            ),
        )
        english_columns = st.columns(4)
        with english_columns[0]:
            listening_score = st.text_input(
                "Listening score",
                value=str(saved_profile.english_test.listening_score)
                if saved_profile and saved_profile.english_test.listening_score is not None
                else "",
            )
        with english_columns[1]:
            reading_score = st.text_input(
                "Reading score",
                value=str(saved_profile.english_test.reading_score)
                if saved_profile and saved_profile.english_test.reading_score is not None
                else "",
            )
        with english_columns[2]:
            writing_score = st.text_input(
                "Writing score",
                value=str(saved_profile.english_test.writing_score)
                if saved_profile and saved_profile.english_test.writing_score is not None
                else "",
            )
        with english_columns[3]:
            speaking_score = st.text_input(
                "Speaking score",
                value=str(saved_profile.english_test.speaking_score)
                if saved_profile and saved_profile.english_test.speaking_score is not None
                else "",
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
        occupation_skill_level = st.selectbox(
            "ANZSCO skill level (needed for reformed work points)",
            options=(None, 1, 2, 3, 4, 5),
            index=(
                0
                if not saved_profile
                or saved_profile.occupation_skill_level is None
                else saved_profile.occupation_skill_level
            ),
            format_func=lambda value: "Unknown" if value is None else f"Skill Level {value}",
        )
        nomination_confirmed = st.selectbox(
            "Subclass 190 State or Territory nomination in effect",
            options=UNKNOWN_YES_NO,
            index=(
                0
                if not saved_profile or saved_profile.nomination_confirmed is None
                else 1 if saved_profile.nomination_confirmed else 2
            ),
        )
        nomination_group = st.selectbox(
            "State or Territory group for reformed Subclass 190 points",
            options=(None, 1, 2, 3, 4, 5),
            index=(
                0
                if not saved_profile or saved_profile.nomination_group is None
                else saved_profile.nomination_group
            ),
            format_func=lambda value: "Unknown" if value is None else f"Group {value}",
        )
        regional_sponsorship_accepted = st.selectbox(
            "Subclass 491 nomination or family sponsorship accepted",
            options=UNKNOWN_YES_NO,
            index=(
                0
                if not saved_profile
                or saved_profile.regional_sponsorship_accepted is None
                else 1 if saved_profile.regional_sponsorship_accepted else 2
            ),
        )
        regional_sponsorship_group = st.selectbox(
            "State or Territory group for reformed Subclass 491 points",
            options=(None, 1, 2, 3, 4, 5),
            index=(
                0
                if not saved_profile or saved_profile.regional_sponsorship_group is None
                else saved_profile.regional_sponsorship_group
            ),
            format_func=lambda value: "Unknown" if value is None else f"Group {value}",
        )
        submitted = st.form_submit_button("Save profile")

    profile_for_assessment = saved_profile
    if submitted:
        raw_scores = {
            "listening": listening_score,
            "reading": reading_score,
            "writing": writing_score,
            "speaking": speaking_score,
        }
        invalid_scores = [
            name
            for name, value in raw_scores.items()
            if value.strip() and _parse_test_score(value) is None
        ]
        if overall_score.strip() and _parse_overall_score(overall_score) is None:
            invalid_scores.append("overall")
        profile: ApplicantProfile | None = None
        if invalid_scores:
            st.error(
                "Enter numeric component scores (or OET grades A–E) for: "
                + ", ".join(invalid_scores)
                + "."
            )
            profile = None
        else:
            profile = ApplicantProfile(
                applicant_id=applicant_id,
                age=int(age) if age is not None else None,
                partner_status=partner_status,
                partner=PartnerProfile(
                    status=partner_status,
                    competent_english=_optional_answer(partner_competent_english),
                    skilled=_optional_answer(partner_skilled),
                    age=int(partner_age) if partner_age is not None else None,
                    same_subclass_applicant=_optional_answer(partner_same_subclass),
                    australian_citizen_or_pr=_optional_answer(partner_australian),
                    qualification=partner_qualification,
                    qualification_australian=_optional_answer(
                        partner_qualification_australian
                    ),
                    recognised_standard=_optional_answer(
                        partner_qualification_recognised
                    ),
                    english_proficiency=partner_english_proficiency,
                ),
                education_level=education_level,
                qualification=Qualification(
                    level=education_level,
                    australian=_optional_answer(australian_qualification),
                    recognised_standard=_optional_answer(qualification_recognised),
                    trade_qualification=_optional_answer(trade_qualification),
                    assessing_authority_suitable=_optional_answer(
                        assessing_authority_suitable
                    ),
                    australian_study_requirement=_optional_answer(australian_study),
                    specialist_education=_optional_answer(specialist_education),
                    professional_year=_optional_answer(professional_year),
                    credentialled_community_language=_optional_answer(
                        community_language
                    ),
                    regional_study=_optional_answer(regional_study),
                    priority_skills_met=_optional_answer(priority_skills),
                ),
                english_test=EnglishTestResult(
                    test_type=test_type,
                    test_date=test_date,
                    overall_score=_parse_overall_score(overall_score),
                    listening_score=_parse_test_score(listening_score),
                    reading_score=_parse_test_score(reading_score),
                    writing_score=_parse_test_score(writing_score),
                    speaking_score=_parse_test_score(speaking_score),
                    at_test_center=_optional_answer(test_center),
                    toefl_for_australia=_optional_answer(toefl_for_australia),
                    cambridge_paper_based=_optional_answer(cambridge_paper_based),
                ),
                employment=EmploymentHistory(
                    overseas_years=(
                        float(overseas_years) if overseas_years is not None else None
                    ),
                    australian_years=(
                        float(australian_years)
                        if australian_years is not None
                        else None
                    ),
                ),
                occupation_code=occupation_code.strip() or None,
                occupation_skill_level=occupation_skill_level,
                nomination_confirmed=_optional_answer(nomination_confirmed),
                nomination_group=nomination_group,
                regional_sponsorship_accepted=_optional_answer(
                    regional_sponsorship_accepted
                ),
                regional_sponsorship_group=regional_sponsorship_group,
                visa_subclasses=(subclass,),
            )
        if profile is not None:
            try:
                profile.validate()
            except ApplicantValidationError as error:
                st.error(str(error))
            else:
                st.session_state["applicant_profiles"][profile.applicant_id] = profile
                profile_for_assessment = profile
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
    if profile_for_assessment:
        _render_points_assessment(
            profile_for_assessment,
            subclass,
            application_date,
            invitation_date,
        )

    st.subheader("Profile assistant")
    st.caption(
        "Use the guided chat instead of the form, or continue a profile by answering "
        "the assistant's questions."
    )

    if "profile_chat" not in st.session_state:
        st.session_state["profile_chat"] = {
            "index": 0,
            "answers": {},
            "messages": [
                {
                    "role": "assistant",
                    "content": (
                        "Hi! I'll help you put together an applicant profile. "
                        "Answer naturally, ask me to explain anything, or say "
                        "“skip” if you don't know."
                    ),
                },
                {
                    "role": "assistant",
                    "content": CHAT_FIELDS[0][1],
                }
            ],
            "complete": False,
        }

    chat_state = st.session_state["profile_chat"]

    if st.button("Restart profile chat"):
        st.session_state["profile_chat"] = {
            "index": 0,
            "answers": {},
            "messages": [
                {
                    "role": "assistant",
                    "content": (
                        "Hi! Let's start a new profile. Answer naturally, ask "
                        "me to explain anything, or say “skip” if you're unsure."
                    ),
                },
                {
                    "role": "assistant",
                    "content": CHAT_FIELDS[0][1],
                }
            ],
            "complete": False,
        }
        st.rerun()

    for message in chat_state["messages"]:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    if not chat_state["complete"]:
        chat_reply = st.chat_input("Ask a question or reply in your own words")
        if chat_reply:
            chat_state["messages"].append(
                {"role": "user", "content": chat_reply}
            )
            field, _ = CHAT_FIELDS[chat_state["index"]]
            help_response = get_chat_help_response(chat_reply, field)
            if help_response:
                chat_state["messages"].append(
                    {"role": "assistant", "content": help_response}
                )
                chat_state["messages"].append(
                    {"role": "assistant", "content": CHAT_FIELDS[chat_state["index"]][1]}
                )
            else:
                parsed, error = parse_chat_answer(field, chat_reply)
                if error:
                    chat_state["messages"].append(
                        {"role": "assistant", "content": error}
                    )
                else:
                    chat_state["answers"][field] = parsed
                    chat_state["index"] += 1

                    if chat_state["index"] < len(CHAT_FIELDS):
                        next_question = CHAT_FIELDS[chat_state["index"]][1]
                        chat_state["messages"].append(
                            {"role": "assistant", "content": next_question}
                        )
                    else:
                        answers = chat_state["answers"]
                        partner_status = PartnerStatus(
                            answers["partner_status"] or "unknown"
                        )
                        education_level = EducationLevel(
                            answers["education_level"] or "unknown"
                        )
                        english_scores = answers.get("english_scores") or {}
                        profile = ApplicantProfile(
                            applicant_id=str(answers["applicant_id"]),
                            age=answers["age"],
                            partner_status=partner_status,
                            partner=PartnerProfile(status=partner_status),
                            education_level=education_level,
                            qualification=Qualification(level=education_level),
                            english_test=EnglishTestResult(
                                test_type=EnglishTestType(
                                    answers["test_type"] or "unknown"
                                ),
                                overall_score=english_scores.get("overall"),
                                listening_score=english_scores.get("listening"),
                                reading_score=english_scores.get("reading"),
                                writing_score=english_scores.get("writing"),
                                speaking_score=english_scores.get("speaking"),
                                test_date=english_scores.get("test_date"),
                                at_test_center=english_scores.get("at_test_center"),
                                toefl_for_australia=english_scores.get(
                                    "toefl_for_australia"
                                ),
                                cambridge_paper_based=english_scores.get(
                                    "cambridge_paper_based"
                                ),
                            ),
                            employment=EmploymentHistory(
                                overseas_years=answers["overseas_years"],
                                australian_years=answers["australian_years"],
                            ),
                            occupation_code=answers["occupation_code"],
                            visa_subclasses=("189", "190", "491"),
                        )

                        try:
                            profile.validate()
                        except ApplicantValidationError as error:
                            chat_state["messages"].append(
                                {
                                    "role": "assistant",
                                    "content": f"I couldn't save that profile yet: {error}",
                                }
                            )
                            chat_state["complete"] = True
                        else:
                            applicant_id = profile.applicant_id
                            if applicant_id in st.session_state["applicant_profiles"]:
                                suffix = 2
                                while f"{applicant_id}-{suffix}" in st.session_state["applicant_profiles"]:
                                    suffix += 1
                                applicant_id = f"{applicant_id}-{suffix}"
                                profile = replace(profile, applicant_id=applicant_id)

                            st.session_state["applicant_profiles"][applicant_id] = profile
                            chat_state["saved_profile_id"] = applicant_id
                            chat_state["messages"].append(
                                {
                                    "role": "assistant",
                                    "content": (
                                        f"Thanks, {applicant_id}'s profile is saved for "
                                        "this session. You can still ask me what the "
                                        "calculator supports."
                                    ),
                                }
                            )
                            chat_state["complete"] = True

            st.rerun()
    else:
        follow_up = st.chat_input("Ask about this profile or the calculator")
        if follow_up:
            chat_state["messages"].append({"role": "user", "content": follow_up})
            response = get_chat_help_response(follow_up, "")
            if response is None:
                response = (
                    "I can explain the saved profile and the calculator's current "
                    "points categories, but I can't provide personal migration "
                    "advice or confirm visa eligibility."
                )
            chat_state["messages"].append(
                {"role": "assistant", "content": response}
            )
            st.rerun()

    saved_chat_profile_id = chat_state.get("saved_profile_id")
    if saved_chat_profile_id:
        chat_profile = st.session_state["applicant_profiles"].get(saved_chat_profile_id)
        if chat_profile and (
            not profile_for_assessment
            or chat_profile.applicant_id != profile_for_assessment.applicant_id
        ):
            _render_points_assessment(
                chat_profile,
                subclass,
                application_date,
                invitation_date,
            )

    st.warning(
        "This points estimate is based on the rules selected and information entered. "
        "It is not a visa eligibility assessment, invitation prediction, or migration advice."
    )


if __name__ == "__main__":
    render_dashboard()
=======
from pathlib import Path
import sys

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = PROJECT_ROOT / "src"
if str(SOURCE_ROOT) not in sys.path:
    sys.path.insert(0, str(SOURCE_ROOT))

from immigration_sim import health_status


st.set_page_config(
    page_title="Australian Immigration Simulator",
    page_icon=":australia:",
    layout="wide",
)

st.title("Australian Immigration Simulator")
st.write(
    "Explore Australia skilled migration profiles, points calculations, "
    "historical invitation information and hypothetical scenarios."
)

st.warning(
    "This application is informational only. It does not provide migration "
    "advice, establish visa eligibility or guarantee an invitation or visa grant."
)

col1, col2, col3 = st.columns(3)
with col1:
    st.subheader("Applicant Profile")
    st.caption("Create and compare applicant scenarios.")
with col2:
    st.subheader("Points Calculator")
    st.caption("Points calculation will be added in a later implementation phase.")
with col3:
    st.subheader("Historical and Simulation Views")
    st.caption("Official historical data and hypothetical simulations remain separate.")

health = health_status()
st.caption(f"Service status: {health['status']}")

>>>>>>> 3a282b0 (xz)
