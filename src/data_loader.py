"""Data loading utilities."""
import json
from pathlib import Path
from typing import List, Optional

from src.config import CANDIDATES_FILE, SAMPLE_JOBS_FILE, DATA_DIR
from src.models import Candidate, JobRequirement


def load_candidates() -> List[Candidate]:
    """Load candidate profiles from JSON file."""
    try:
        with open(CANDIDATES_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return [Candidate(**item) for item in data.get("candidates", [])]
    except FileNotFoundError:
        return []
    except Exception as e:
        print(f"Error loading candidates: {e}")
        return []


def load_sample_jobs() -> List[dict]:
    """Load sample job descriptions from JSON file."""
    try:
        with open(SAMPLE_JOBS_FILE, "r", encoding="utf-8") as f:
            return json.load(f).get("jobs", [])
    except FileNotFoundError:
        return []
    except Exception as e:
        print(f"Error loading sample jobs: {e}")
        return []


def save_candidates(candidates: List[Candidate]) -> bool:
    """Save candidate profiles to JSON file."""
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        with open(CANDIDATES_FILE, "w", encoding="utf-8") as f:
            json.dump(
                {"candidates": [c.model_dump() for c in candidates]},
                f,
                indent=2,
            )
        return True
    except Exception as e:
        print(f"Error saving candidates: {e}")
        return False


def get_candidate_by_id(candidate_id: str) -> Optional[Candidate]:
    """Get a specific candidate by ID."""
    candidates = load_candidates()
    for candidate in candidates:
        if candidate.id == candidate_id:
            return candidate
    return None


def get_candidates_count() -> int:
    """Get total number of candidates."""
    return len(load_candidates())