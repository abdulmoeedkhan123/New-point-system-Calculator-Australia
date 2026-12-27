"""Guided chat parsing for applicant profile collection."""

import re

from ..models.applicant import EnglishTestType


def parse_chat_answer(field: str, text: str) -> tuple[object | None, str | None]:
    """Parse one guided chat answer, returning a value or a retry message."""
    value = text.strip()
    lowered = value.lower()
    normalized = re.sub(r"['’]", "", lowered)
    words = set(re.findall(r"[a-z]+", normalized))

    if lowered in {"skip", "unknown", "not sure", "unsure", "prefer not to say"}:
        if field == "applicant_id":
            return "applicant", None
        if field in (
            "age",
            "overall_score",
            "overseas_years",
            "australian_years",
            "occupation_code",
        ):
            return None, None
        if field in (
            "partner_status",
            "education_level",
            "test_type",
            "proficiency",
        ):
            return "unknown", None

    if field == "applicant_id":
        if not value:
            return None, "Please enter a profile name or identifier."
        return value, None

    if field == "age":
        match = re.search(r"\b(\d{1,2})\b", value)
        if not match:
            return None, "Please enter your age as a number."
        age = int(match.group(1))
        if not 18 <= age <= 120:
            return None, "Please enter an age between 18 and 120."
        return age, None

    if field == "partner_status":
        if "single" in words or "no partner" in lowered:
            return "single", None
        if "not" in words or "ineligible" in words or "no points" in lowered:
            return "partner_not_points_eligible", None
        if "eligible" in words or "points" in words or "partnered" in words:
            return "partner_points_eligible", None
        return None, "No problem—please say single, partnered, or skip if you are unsure."

    if field == "education_level":
        if "doctorate" in words or "phd" in words or "doctoral" in words:
            return "doctorate", None
        if words.intersection({"honours", "honors", "master", "masters", "postgraduate", "postgrad"}):
            return "honours_or_masters_degree", None
        if "bachelor" in words or "undergraduate" in words:
            return "bachelor_degree", None
        if "diploma" in words or "certificate" in words:
            return "diploma_or_certificate", None
        if "secondary" in words or "school" in words:
            return "secondary", None
        if "none" in words or "no" in words and "qualification" in words:
            return "no_formal_qualification", None
        return None, (
            "Thanks. I couldn't quite match that to a qualification. A master's "
            "or postgraduate degree is fine to describe in your own words; you "
            "can also say skip if you're unsure."
        )

    if field == "test_type":
        for test_type in EnglishTestType:
            if test_type is EnglishTestType.UNKNOWN:
                continue
            if test_type.value in lowered:
                return test_type.value, None
        if "cambridge" in lowered:
            return EnglishTestType.CAMBRIDGE.value, None
        if "occupational" in lowered or "oet" in lowered:
            return EnglishTestType.OET.value, None
        return None, "Please enter IELTS, PTE, TOEFL, Cambridge, or OET."

    if field == "proficiency":
        if "superior" in words:
            return "superior", None
        if "proficient" in words:
            return "proficient", None
        if "competent" in words:
            return "competent", None
        return None, "You can say superior, proficient, competent, or skip if you are unsure."

    if field == "overall_score":
        if lowered in ("none", "no test", "not taken"):
            return None, None
        try:
            score = float(value)
        except ValueError:
            return None, "Please enter the overall English score as a number."
        if not 0 <= score <= 10:
            return None, "Please enter an overall score between 0 and 10."
        return score, None

    if field in ("overseas_years", "australian_years"):
        if lowered in ("none", "nil", "no", "0"):
            return 0.0, None
        try:
            years = float(value)
        except ValueError:
            return None, "Please enter a number of years."
        if years < 0:
            return None, "Please enter zero or a positive number of years."
        return years, None

    if field == "occupation_code":
        digits = re.search(r"\b\d{6}\b", value)
        if not digits:
            return None, "If you know it, enter the 6-digit ANZSCO code; otherwise, say skip."
        return digits.group(0), None

    return None, "I could not understand that answer."


def get_chat_help_response(message: str, current_field: str) -> str | None:
    """Answer common profile and calculator questions without advancing the chat."""
    lowered = message.strip().lower()
    if lowered in {"hi", "hello", "hey", "good morning", "good afternoon"}:
        return (
            "Hi! Happy to help. You can answer in your own words, ask me to "
            "explain a question, or say “skip” if you don't know something."
        )

    if any(phrase in lowered for phrase in ("what can you do", "what can you help", "help me")):
        return (
            "I can help you build an applicant profile, explain the questions, "
            "and show the age and English points categories this calculator "
            "currently supports. I can't determine full visa eligibility or "
            "provide migration advice. This is not legal advice."
        )

    if any(phrase in lowered for phrase in ("what points", "my points", "how many points", "score")):
        return (
            "At the moment, the calculator assesses age and English points only. "
            "It does not calculate a complete GSM score, so I won't present a "
            "partial result as your total."
        )

    if any(phrase in lowered for phrase in ("visa", "eligible", "eligibility", "migration advice")):
        return (
            "This tool is for general information and profile planning. It does "
            "not decide visa eligibility or replace advice from a registered "
            "migration professional."
        )

    if any(phrase in lowered for phrase in ("why", "what does", "what is", "explain")):
        explanations = {
            "applicant_id": "A profile name helps you identify this scenario. It can be any label you choose.",
            "age": "Age can affect points, and the applicable rules assess age at invitation. The application date selects the rule version.",
            "partner_status": "Partner circumstances can affect a future points assessment. This chat records your answer but does not decide partner eligibility.",
            "education_level": "The highest qualification can affect a future points assessment. This records the qualification level only; it does not verify equivalency.",
            "test_type": "The test name helps describe your English evidence. This chat does not verify test validity or convert test scores into proficiency.",
            "proficiency": "Superior and proficient English currently have implemented points categories. Competent English receives no points in this category.",
            "overall_score": "The score helps record your test result, but this version does not map scores to a proficiency level.",
            "overseas_years": "This records overseas skilled work history for a future employment category; that category is not yet implemented.",
            "australian_years": "This records Australian skilled work history for a future employment category; that category is not yet implemented.",
            "occupation_code": "The ANZSCO code helps identify an occupation. It is recorded here but occupation eligibility is not assessed.",
        }
        explanation = explanations.get(current_field)
        if explanation:
            return explanation

    if "?" in message or any(word in lowered for word in ("tell me about", "i want to know")):
        return (
            "I can explain this profile form and the calculator's current age "
            "and English features. I don't want to guess at immigration rules; "
            "for personal visa advice, please consult a registered professional."
        )

    return None
