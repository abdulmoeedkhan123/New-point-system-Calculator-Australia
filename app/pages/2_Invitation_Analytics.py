"""Business-intelligence view of published SkillSelect invitation history."""

from pathlib import Path

import streamlit as st

from immigration_sim.historical import (
    annual_invitation_trend,
    filter_invitation_insights,
    invitation_trend,
    load_invitation_insights,
    occupation_score_insights,
    summarize_invitations,
)
from immigration_sim.points import (
    calculate_points,
    RulesetMode,
)


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
DATASET_PATH = (
    REPOSITORY_ROOT
    / "data"
    / "processed"
    / "home_affairs_invitation_rounds_2024_2026.csv"
)
OFFICIAL_ROUNDS_URL = (
    "https://immi.homeaffairs.gov.au/visas/working-in-australia/"
    "skillselect/rounds/previous-rounds"
)


st.set_page_config(
    page_title="Invitation Analytics | Australian Skilled Migration",
    page_icon=":bar_chart:",
    layout="wide",
)
st.title("Invitation Intelligence Dashboard")
st.write(
    "Explore published Department of Home Affairs SkillSelect invitation rounds "
    "for 2024–2026 by year, visa subclass, and ANZSCO occupation."
)
st.warning(
    "Historical invitation data is descriptive, not predictive. Federal subclass "
    "189 and family-sponsored subclass 491 rounds are separate from State/Territory "
    "subclass 190 and 491 nominations. Policy, occupation ceilings, shortages, "
    "EOI rankings, points, and application volumes can all change."
)

try:
    records = load_invitation_insights(DATASET_PATH)
except (OSError, ValueError) as error:
    st.error(f"Invitation dataset could not be loaded: {error}")
    st.stop()
if any(record.verification_status != "verified" for record in records):
    st.error(
        "Source verification is pending. These rows were transcribed from indexed "
        "official Home Affairs results because an immutable official-page download "
        "was unavailable. Use the dashboard for historical review, not as verified "
        "legal or eligibility evidence."
    )

with st.sidebar:
    st.header("Dashboard filters")
    years = tuple(
        sorted({record.round_date.year for record in records}, reverse=True)
    )
    selected_years = tuple(
        st.multiselect(
            "Calendar years",
            options=years,
            default=years,
        )
    )
    subclasses = tuple(
        sorted({record.visa_subclass for record in records})
    )
    selected_subclasses = tuple(
        st.multiselect(
            "Visa subclasses",
            options=subclasses,
            default=subclasses,
        )
    )
    saved_profile = st.session_state.get("applicant_profiles", {}).get(
        "applicant-1"
    )
    default_anzsco = (
        getattr(saved_profile, "anzsco_code", "")
        if saved_profile is not None
        else ""
    ) or ""
    occupation_query = st.text_input(
        "ANZSCO code or occupation",
        value=default_anzsco,
        placeholder="e.g. 234111 or Agricultural Consultant",
        help="Filters occupation-score tables and charts only.",
    )

round_records = filter_invitation_insights(
    records,
    years=selected_years,
    subclasses=selected_subclasses,
)
occupation_records = filter_invitation_insights(
    round_records,
    occupation_query=occupation_query,
)
round_summary = summarize_invitations(round_records)
occupation_summary = summarize_invitations(
    tuple(record for record in occupation_records if record.occupation_code)
)

metric_columns = st.columns(5)
metric_columns[0].metric("Published invitations", f"{round_summary.total_invitations:,}")
metric_columns[1].metric("Invitation results", round_summary.round_count)
metric_columns[2].metric("ANZSCO occupations", occupation_summary.occupation_count)
metric_columns[3].metric(
    "Median published score",
    (
        str(occupation_summary.median_occupation_score)
        if occupation_summary.median_occupation_score is not None
        else "N/A"
    ),
)
metric_columns[4].metric(
    "Score range",
    (
        f"{occupation_summary.minimum_occupation_score}–"
        f"{occupation_summary.maximum_occupation_score}"
        if occupation_summary.minimum_occupation_score is not None
        else "N/A"
    ),
)

trend = invitation_trend(round_records)
annual = annual_invitation_trend(round_records)
st.header("Invitation volume")
if not trend:
    st.info("Select at least one year and one subclass to display invitation trends.")
else:
    trend_left, trend_right = st.columns(2)
    with trend_left:
        st.subheader("Invitations by round")
        st.line_chart(
            trend,
            x="Round date",
            y="Invitations",
            color="Subclass",
        )
    with trend_right:
        st.subheader("Annual invitations")
        st.bar_chart(
            annual,
            x="Year",
            y="Invitations",
            color="Subclass",
        )
    st.caption(
        "Counts use rows that represent a published federal invitation round. "
        "Occupation-specific rows are excluded from totals to avoid double-counting."
    )

st.header("Occupation and ANZSCO analytics")
score_rows = occupation_score_insights(occupation_records)
if score_rows:
    score_columns = st.columns((2, 1))
    with score_columns[0]:
        st.subheader("Published minimum-score observations")
        st.bar_chart(
            score_rows,
            x="Occupation",
            y="Lowest published minimum",
            color="Subclass",
            horizontal=True,
        )
    with score_columns[1]:
        st.subheader("Coverage")
        st.write(
            "Scores are shown only when Home Affairs published an "
            "occupation-specific minimum for the indexed round."
        )
        st.metric(
            "Published observations",
            sum(row["Published observations"] for row in score_rows),
        )
        st.metric("Unique ANZSCO codes", len({row["ANZSCO"] for row in score_rows}))

    st.dataframe(score_rows, hide_index=True, width="stretch")
else:
    st.info(
        "No occupation-specific minimum score is present for this filter. "
        "Clear the ANZSCO search or choose another year/subclass."
    )

st.subheader("Applicant score versus published history")
if saved_profile is None:
    st.info(
        "Calculate an applicant profile on the Points Calculator page to compare "
        "its known score with historical occupation thresholds."
    )
elif not getattr(saved_profile, "anzsco_code", None):
    st.info(
        "Return to the Points Calculator and enter an ANZSCO code to enable the "
        "occupation comparison."
    )
else:
    selected_mode = st.session_state.get("last_ruleset_mode", RulesetMode.CURRENT)
    exact_rows = [
        record
        for record in round_records
        if record.occupation_code == saved_profile.anzsco_code
        and record.minimum_points is not None
        and record.visa_subclass == saved_profile.subclass.value
    ]
    if selected_mode is RulesetMode.FUTURE_2027:
        st.warning(
            "A 2027 assessment uses the reformed points scale and cannot be "
            "arithmetically compared with 2024–2026 invitation thresholds from "
            "the current points system."
        )
    elif not exact_rows:
        st.info(
            f"No occupation-specific historical score was published for ANZSCO "
            f"{saved_profile.anzsco_code} and subclass "
            f"{saved_profile.subclass.value} in the current filtered data."
        )
    else:
        selected_assessment = calculate_points(saved_profile)
        historical_minimum = min(record.minimum_points for record in exact_rows)
        historical_maximum = max(record.minimum_points for record in exact_rows)
        applicant_columns = st.columns(3)
        applicant_columns[0].metric(
            "Applicant known subtotal",
            selected_assessment.total_points,
        )
        applicant_columns[1].metric(
            "Published range",
            f"{historical_minimum}–{historical_maximum}",
        )
        applicant_columns[2].metric(
            "Gap to lowest published score",
            selected_assessment.total_points - historical_minimum,
        )
        st.caption(
            "The gap is a descriptive arithmetic comparison only. It does not "
            "account for tie-break dates, occupation ceilings, EOI ranking, "
            "eligibility, or future policy, and is shown only for the applicant's "
            "matching subclass under the current points scale."
        )

st.header("Published round details")
round_details = [
    {
        "Round date": record.round_date.isoformat(),
        "Subclass": record.visa_subclass,
        "Invitations": record.invitation_count,
        "Tie-break": record.tie_breaking_information or "",
        "Verification": record.verification_status,
    }
    for record in round_records
    if record.occupation_code is None
]
st.dataframe(round_details, hide_index=True, width="stretch")

st.header("Data provenance and interpretation")
st.markdown(
    f"Official source: [Department of Home Affairs — SkillSelect rounds]({OFFICIAL_ROUNDS_URL})"
)
st.write(
    "Coverage: calendar years 2024–2026. Source SHA-256 and verification state "
    "are retained in every processed record. Fetch limitations and source notes "
    "are archived under `archive/data/fetches/`."
)
with st.expander("Why occupation matters beyond points"):
    st.write(
        "A points score alone does not determine invitation outcomes. Home Affairs "
        "states that invitation volume and occupations vary with economic needs, "
        "applications on hand, occupation ceilings, and applicant ranking. "
        "State/Territory nominations also trigger invitations outside the federal "
        "round sequence. Use ANZSCO-specific history as context only."
    )
