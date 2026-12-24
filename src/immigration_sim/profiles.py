"""Profile repository operations independent of the user interface."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from .models import Applicant


def save_profile(profile: Applicant, directory: str | Path) -> Path:
    """Save a profile as one JSON file without overwriting a different ID."""
    profile.touch()
    directory_path = Path(directory)
    directory_path.mkdir(parents=True, exist_ok=True)
    path = directory_path / f"{profile.applicant_id}.json"
    if path.exists():
        raise FileExistsError(f"Profile already exists: {path}")
    path.write_text(
        json.dumps(profile.to_dict(), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return path


def update_profile(profile: Applicant, directory: str | Path) -> Path:
    """Update an existing profile JSON file."""
    profile.touch()
    directory_path = Path(directory)
    path = directory_path / f"{profile.applicant_id}.json"
    if not path.exists():
        raise FileNotFoundError(f"Profile does not exist: {path}")
    path.write_text(
        json.dumps(profile.to_dict(), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return path


def load_profile(applicant_id: str, directory: str | Path) -> Applicant:
    """Load one profile JSON file."""
    path = Path(directory) / f"{applicant_id}.json"
    if not path.exists():
        raise FileNotFoundError(f"Profile does not exist: {path}")
    return Applicant.from_dict(json.loads(path.read_text(encoding="utf-8")))


def list_profiles(directory: str | Path) -> list[Applicant]:
    """Load all profiles in a directory."""
    directory_path = Path(directory)
    if not directory_path.exists():
        return []
    profiles: Iterable[Applicant] = (
        Applicant.from_dict(json.loads(path.read_text(encoding="utf-8")))
        for path in sorted(directory_path.glob("*.json"))
    )
    return list(profiles)
