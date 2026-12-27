"""Guided chat parsing for applicant profile collection."""

import re

from ..models.applicant import (
    EnglishTestType,
)


def parse_chat_answer(field: str, text: str) -> tuple[object | None, str | None]:
    """Parse one guided chat answer, returning a value or a retry message."""
    value = text.strip()
    lowered = value.lower()

    if field == "applicant_id":
        if not value:
            return None, "Please enter a profile name or identifier."
        return value, None

    if field == "age":
        match = re.search(r"\b(\d{1,3})\b", value)
        if not match:
            return None, "Please enter your age as a number."
        age = int(match.group(1))
        if not 18 <= age <= 120:
            return None, "Please enter an age between 18 and 120."
        return age, None

    if field == "partner_status":
        if "eligible" in lowered or "points" in lowered:
            return "partner_points_eligible", None
        if "not eligible" in lowered or "no partner" in lowered or "single" in lowered:
            if "single" in lowered:
                return "single", None
            return "partner_not_points_eligible", None
        return None, "Please answer: single, partner points eligible, or partner not points eligible."

    if field == "education_level":
        if "doctorate" in lowered or "phd" in lowered:
            return "doctorate", None
        if "honours" in lowered or "masters" in lowered:
            return "honours_or_masters_degree", None
        if "bachelor" in lowered or "degree" in lowered:
            return "bachelor_degree", None
        if "diploma" in lowered or "certificate" in lowered:
            return "diploma_or_certificate", None
        if "secondary" in lowered or "high school" in lowered:
            return "secondary", None
        if "none" in lowered or "no formal" in lowered:
            return "no_formal_qualification", None
        return None, "Please enter doctorate, honours/masters, bachelor, diploma/certificate, secondary, or no formal qualification."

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
        if "superior" in lowered:
            return "superior", None
        if "proficient" in lowered:
            return "proficient", None
        if "competent" in lowered:
            return "competent", None
        return None, "Please enter superior, proficient, or competent."

    if field == "overall_score":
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
            return None, "Please enter a 6-digit ANZSCO occupation code."
        return digits.group(0), None

    return None, "I could not understand that answer."
