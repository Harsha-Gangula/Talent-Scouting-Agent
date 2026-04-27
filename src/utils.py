"""Utility functions."""
from typing import List, Dict, Any
import json


def load_json_file(file_path: str) -> Dict[str, Any]:
    """Load and parse a JSON file."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except Exception as e:
        print(f"Error loading {file_path}: {e}")
        return {}


def save_json_file(file_path: str, data: Dict[str, Any]) -> bool:
    """Save data to a JSON file."""
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        return True
    except Exception as e:
        print(f"Error saving {file_path}: {e}")
        return False


def format_list_display(items: List[str], max_items: int = 5) -> str:
    """Format a list for display."""
    if not items:
        return "None"
    display = ", ".join(items[:max_items])
    if len(items) > max_items:
        display += f" (+{len(items) - max_items} more)"
    return display


def truncate_text(text: str, max_length: int = 100) -> str:
    """Truncate text to max length."""
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."


def get_availability_label(availability: str) -> str:
    """Get human-readable availability label."""
    labels = {
        "immediately": "Immediately",
        "2_weeks": "2 Weeks Notice",
        "1_month": "1 Month Notice",
        "3_months": "3 Months Notice",
        "not-looking": "Not Looking",
    }
    return labels.get(availability, availability)


def get_work_preference_label(preference: str) -> str:
    """Get human-readable work preference label."""
    labels = {
        "remote": "Remote",
        "hybrid": "Hybrid",
        "onsite": "On-site",
    }
    return labels.get(preference, preference)


def format_salary(salary: str) -> str:
    """Format salary string for display."""
    if not salary:
        return "Not specified"
    return salary