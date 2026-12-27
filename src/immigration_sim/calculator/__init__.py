"""Points calculation services."""

from .age_calculator import AgePointsResult, calculate_age_points
from .english_calculator import EnglishPointsResult, calculate_english_points

__all__ = [
    "AgePointsResult",
    "calculate_age_points",
    "EnglishPointsResult",
    "calculate_english_points",
]
