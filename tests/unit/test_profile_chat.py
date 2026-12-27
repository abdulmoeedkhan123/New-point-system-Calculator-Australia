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
        ("proficiency", "superior English", "superior"),
        ("overall_score", "8.0", 8.0),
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
        ("proficiency", "not sure", "unknown"),
        ("overall_score", "skip", None),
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


@pytest.mark.parametrize(
    ("field", "text"),
    [
        ("age", "young"),
        ("partner_status", "maybe"),
        ("education_level", "other"),
        ("test_type", "French"),
        ("proficiency", "excellent"),
        ("overall_score", "eleven"),
        ("overseas_years", "-1"),
        ("occupation_code", "engineer"),
    ],
)
def test_profile_chat_invalid_answers_request_retry(field: str, text: str) -> None:
    value, error = parse_chat_answer(field, text)

    assert value is None
    assert error
