from pathlib import Path

from immigration_sim.historical import (
    annual_invitation_trend,
    filter_invitation_insights,
    invitation_trend,
    load_invitation_insights,
    occupation_score_insights,
    summarize_invitations,
)


DATASET = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "processed"
    / "home_affairs_invitation_rounds_2024_2026.csv"
)


def test_invitation_dataset_loads_three_calendar_years_with_anzsco_codes() -> None:
    records = load_invitation_insights(DATASET)

    assert {record.round_date.year for record in records} == {2024, 2025, 2026}
    assert any(record.visa_subclass == "491" for record in records)
    assert any(
        record.occupation_code == "234111" and record.minimum_points == 80
        for record in records
    )
    assert all(record.source_sha256 for record in records)


def test_summary_and_trends_do_not_double_count_occupation_rows() -> None:
    records = load_invitation_insights(DATASET)
    summary = summarize_invitations(records)
    trend = invitation_trend(records)
    annual = annual_invitation_trend(records)

    assert summary.total_invitations == 75602
    assert summary.round_count == 14
    assert len(trend) == 14
    assert sum(row["Invitations"] for row in annual) == summary.total_invitations


def test_anzsco_filter_drives_occupation_analytics() -> None:
    records = load_invitation_insights(DATASET)
    filtered = filter_invitation_insights(records, occupation_query="234111")
    insights = occupation_score_insights(filtered)

    assert {row["ANZSCO"] for row in insights} == {"234111"}
    assert {row["Subclass"] for row in insights} == {"189", "491"}
    assert min(row["Lowest published minimum"] for row in insights) == 65
