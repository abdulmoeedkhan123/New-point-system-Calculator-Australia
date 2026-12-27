from datetime import date

import pytest

from immigration_sim import get_chat_help_response, parse_chat_answer


@pytest.mark.parametrize(
    ("field", "text", "expected"),
    [
        ("age", "I am 32", 32),
        ("partner_status", "single", "single"),
        ("partner_status", "my partner is not eligible for points", "partner_not_points_eligible"),
        ("education_level", "bachelor degree", "bachelor_degree"),
        ("education_level", "Master's degree", "honours_or_masters_degree"),
        ("education_level", "I completed a master's", "honours_or_masters_degree"),
        ("education_level", "postgraduate qualification", "honours_or_masters_degree"),
        ("test_type", "IELTS", "ielts"),
        (
            "english_scores",
            "overall 8, listening 8.5, reading 8, writing 7.5, speaking 8",
            {
                "overall": 8.0,
                "listening": 8.5,
                "reading": 8.0,
                "writing": 7.5,
                "speaking": 8.0,
                "test_date": None,
                "at_test_center": None,
                "toefl_for_australia": None,
                "cambridge_paper_based": None,
            },
        ),
        (
            "english_scores",
            "overall 500, listening A, reading B, writing B, speaking C; "
            "test date 2026-01-20; secure test centre yes",
            {
                "overall": 500.0,
                "listening": "A",
                "reading": "B",
                "writing": "B",
                "speaking": "C",
                "test_date": date(2026, 1, 20),
                "at_test_center": True,
                "toefl_for_australia": None,
                "cambridge_paper_based": None,
            },
        ),
        ("overseas_years", "3.5", 3.5),
        ("australian_years", "none", 0.0),
        ("occupation_code", "ANZSCO 261313", "261313"),
    ],
)
def test_profile_chat_answers_are_parsed(
    field: str,
    text: str,
    expected: object,
) -> None:
    value, error = parse_chat_answer(field, text)

    assert error is None
    assert value == expected


@pytest.mark.parametrize(
    ("field", "text", "expected"),
    [
        ("age", "skip", None),
        ("partner_status", "prefer not to say", "unknown"),
        ("education_level", "not sure", "unknown"),
        ("test_type", "skip", "unknown"),
        ("english_scores", "skip", None),
        ("overseas_years", "not sure", None),
        ("australian_years", "skip", None),
    ],
)
def test_profile_chat_allows_unknown_answers(
    field: str,
    text: str,
    expected: object,
) -> None:
    value, error = parse_chat_answer(field, text)

    assert error is None
    assert value == expected


def test_chat_can_explain_current_question_without_advancing() -> None:
    response = get_chat_help_response(
        "Why do you need to know my education?",
        "education_level",
    )

    assert response
    assert "qualification" in response.lower()


def test_chat_answers_what_it_can_help_with() -> None:
    response = get_chat_help_response("What can you help me with?", "age")

    assert response
    assert "profile" in response.lower()
    assert "not legal advice" in response.lower()


def test_english_score_answer_is_not_mistaken_for_a_points_question() -> None:
    response = get_chat_help_response(
        "overall score 8, listening 8.5, reading 8, writing 7.5, speaking 8",
        "english_scores",
    )

    assert response is None


@pytest.mark.parametrize(
    ("field", "text"),
    [
        ("age", "young"),
        ("partner_status", "maybe"),
        ("education_level", "other"),
        ("test_type", "French"),
        ("english_scores", "overall score is not a number"),
        ("english_scores", "overall score is not a number"),
        ("overseas_years", "-1"),
        ("occupation_code", "engineer"),
    ],
)
def test_profile_chat_invalid_answers_request_retry(field: str, text: str) -> None:
    value, error = parse_chat_answer(field, text)

    assert value is None
    assert error
