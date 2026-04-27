"""Job Description Parser."""
from typing import Dict, Any

from src.models import JobRequirement
from src.llm_client import llm_client


class JDParser:
    """Parser for extracting structured requirements from job descriptions."""

    def parse(self, jd_text: str) -> JobRequirement:
        """Parse raw JD text into structured JobRequirement."""
        parsed_data = llm_client.parse_jd(jd_text)
        return JobRequirement(**parsed_data)

    def get_summary(self, requirements: JobRequirement) -> str:
        """Generate a human-readable summary of parsed requirements."""
        parts = []

        parts.append(f"**Role:** {requirements.role_title}")
        parts.append(f"**Seniority:** {requirements.seniority.title()}")
        parts.append(f"**Domain:** {requirements.domain}")

        if requirements.required_skills:
            parts.append(f"**Required Skills:** {', '.join(requirements.required_skills)}")

        if requirements.nice_to_have_skills:
            parts.append(f"**Nice-to-Have:** {', '.join(requirements.nice_to_have_skills[:3])}")

        parts.append(f"**Experience:** {requirements.min_years_experience}+ years")

        if requirements.location:
            parts.append(f"**Location:** {requirements.location}")

        parts.append(f"**Work Mode:** {requirements.work_mode.title()}")

        if requirements.salary_range:
            parts.append(f"**Salary Range:** {requirements.salary_range}")

        return " | ".join(parts)


def parse_job_description(jd_text: str) -> JobRequirement:
    """Convenience function to parse JD text."""
    parser = JDParser()
    return parser.parse(jd_text)