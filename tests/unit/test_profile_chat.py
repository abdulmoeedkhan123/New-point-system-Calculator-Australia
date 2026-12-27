import pytest

from immigration_sim import parse_chat_answer


@pytest.mark.parametrize(
    ("field", "text", "expected"),
    [
        ("age", "I am 32", 32),
        ("partner_status", "single", "single"),
        ("education_level", "bachelor degree", "bachelor_degree"),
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
    ("field", "text"),
    [
        ("age", "unknown"),
        ("partner_status", "maybe"),
        ("education_level", "other"),
        ("test_type", "not sure"),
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
