"""Candidate Matcher - calculates match scores between jobs and candidates."""
from typing import List, Dict, Any

from src.models import Candidate, JobRequirement, MatchScoreBreakdown
from src.config import (
    REQUIRED_SKILLS_WEIGHT,
    NICE_TO_HAVE_SKILLS_WEIGHT,
    EXPERIENCE_WEIGHT,
    SENIORITY_WEIGHT,
    LOCATION_WEIGHT,
    EDUCATION_WEIGHT,
)


class CandidateMatcher:
    """Matches candidates to job requirements and calculates match scores."""

    def __init__(self):
        self.seniority_map = {
            "junior": 1,
            "mid": 2,
            "senior": 3,
            "lead": 4,
            "principal": 5,
        }

    def calculate_match_score(
        self, candidate: Candidate, job: JobRequirement
    ) -> MatchScoreBreakdown:
        """Calculate overall match score for a candidate-job pair."""
        # Calculate component scores
        required_skills_score = self._calculate_skill_match(
            candidate.skills, job.required_skills
        )
        nice_to_have_score = self._calculate_skill_match(
            candidate.skills, job.nice_to_have_skills
        )
        experience_score = self._calculate_experience_match(
            candidate.years_experience, job.min_years_experience
        )
        seniority_score = self._calculate_seniority_match(
            candidate.title, job.seniority
        )
        location_score = self._calculate_location_match(
            candidate.location, candidate.work_preference, job.location, job.work_mode
        )
        education_score = self._calculate_education_match(
            candidate.education, job.preferred_education
        )

        # Calculate weighted total
        total = (
            required_skills_score * REQUIRED_SKILLS_WEIGHT / 100
            + nice_to_have_score * NICE_TO_HAVE_SKILLS_WEIGHT / 100
            + experience_score * EXPERIENCE_WEIGHT / 100
            + seniority_score * SENIORITY_WEIGHT / 100
            + location_score * LOCATION_WEIGHT / 100
            + education_score * EDUCATION_WEIGHT / 100
        )

        # Generate explanations
        strengths = self._generate_strengths(
            required_skills_score, nice_to_have_score, experience_score, seniority_score
        )
        gaps = self._generate_gaps(
            candidate.skills, job.required_skills, job.nice_to_have_skills
        )
        why_matched = self._generate_why_matched(
            candidate, job, required_skills_score, experience_score
        )
        what_missing = self._generate_what_missing(
            candidate.skills, job.required_skills, job.nice_to_have_skills
        )

        return MatchScoreBreakdown(
            required_skills_score=required_skills_score,
            nice_to_have_score=nice_to_have_score,
            experience_score=experience_score,
            seniority_score=seniority_score,
            location_score=location_score,
            education_score=education_score,
            total_score=round(total, 1),
            strengths=strengths,
            gaps=gaps,
            why_matched=why_matched,
            what_missing=what_missing,
        )

    def _calculate_skill_match(
        self, candidate_skills: List[str], required_skills: List[str]
    ) -> float:
        """Calculate skill match percentage."""
        if not required_skills:
            return 50.0

        candidate_skills_lower = [s.lower() for s in candidate_skills]
        required_lower = [s.lower() for s in required_skills]

        matches = sum(1 for skill in required_lower if skill in candidate_skills_lower)
        return min(100.0, (matches / len(required_lower)) * 100)

    def _calculate_experience_match(
        self, candidate_years: int, required_years: int
    ) -> float:
        """Calculate experience match score."""
        if candidate_years >= required_years:
            # Good fit or over-qualified
            if candidate_years <= required_years + 3:
                return 100.0
            elif candidate_years <= required_years + 7:
                return 85.0
            else:
                return 70.0
        else:
            # Under-qualified
            deficit = required_years - candidate_years
            if deficit <= 1:
                return 75.0
            elif deficit <= 2:
                return 60.0
            else:
                return 40.0

    def _calculate_seniority_match(self, candidate_title: str, job_seniority: str) -> float:
        """Calculate seniority alignment score."""
        title_lower = candidate_title.lower()
        job_seniority_level = self.seniority_map.get(job_seniority.lower(), 2)

        # Determine candidate seniority from title
        candidate_level = 2  # default to mid
        if any(w in title_lower for w in ["principal", "staff", "architect", "director"]):
            candidate_level = 5
        elif any(w in title_lower for w in ["lead", "manager", "head"]):
            candidate_level = 4
        elif any(w in title_lower for w in ["senior", "sr.", "sr "]):
            candidate_level = 3
        elif any(w in title_lower for w in ["junior", "jr.", "jr ", "associate", "entry"]):
            candidate_level = 1

        # Calculate alignment
        diff = abs(candidate_level - job_seniority_level)
        if diff == 0:
            return 100.0
        elif diff == 1:
            return 80.0
        elif diff == 2:
            return 60.0
        else:
            return 40.0

    def _calculate_location_match(
        self,
        candidate_location: str,
        candidate_work_pref: str,
        job_location: str,
        job_work_mode: str,
    ) -> float:
        """Calculate location and work mode compatibility score."""
        score = 50.0  # base score

        # Work mode compatibility
        if candidate_work_pref == job_work_mode:
            score += 25.0
        elif job_work_mode == "hybrid":
            score += 15.0
        elif candidate_work_pref == "remote" and job_work_mode in ["remote", "hybrid"]:
            score += 20.0
        elif candidate_work_pref == "hybrid" and job_work_mode in ["hybrid", "onsite"]:
            score += 10.0

        # Location proximity (simplified)
        cand_loc_lower = candidate_location.lower()
        job_loc_lower = job_location.lower()

        if "remote" in job_loc_lower or "remote" in candidate_work_pref:
            score += 25.0
        elif cand_loc_lower == job_loc_lower:
            score += 25.0
        elif any(city in cand_loc_lower for city in ["san francisco", "sf", "bay area"]) and \
             any(city in job_loc_lower for city in ["san francisco", "sf", "bay area"]):
            score += 25.0
        elif any(city in cand_loc_lower for city in ["new york", "nyc"]) and \
             any(city in job_loc_lower for city in ["new york", "nyc"]):
            score += 25.0
        else:
            # Different cities - check if major tech hub
            major_hubs = ["san francisco", "seattle", "austin", "boston", "new york", "los angeles"]
            if any(hub in cand_loc_lower for hub in major_hubs):
                score += 15.0

        return min(100.0, score)

    def _calculate_education_match(
        self, candidate_education: str, preferred_education: str
    ) -> float:
        """Calculate education relevance score."""
        if not preferred_education:
            return 70.0

        edu_lower = candidate_education.lower()
        pref_lower = preferred_education.lower()

        # Education levels
        edu_levels = {
            "phd": 5,
            "doctoral": 5,
            "master": 4,
            "ms": 4,
            "ma": 4,
            "bachelor": 3,
            "bs": 3,
            "ba": 3,
            "associate": 2,
            "high school": 1,
        }

        candidate_level = 3  # default bachelor's
        for level, value in edu_levels.items():
            if level in edu_lower:
                candidate_level = value
                break

        preferred_level = 3
        for level, value in edu_levels.items():
            if level in pref_lower:
                preferred_level = value
                break

        if candidate_level >= preferred_level:
            return 100.0
        elif candidate_level >= preferred_level - 1:
            return 75.0
        else:
            return 50.0

    def _generate_strengths(
        self,
        required_skills_score: float,
        nice_to_have_score: float,
        experience_score: float,
        seniority_score: float,
    ) -> List[str]:
        """Generate list of candidate strengths."""
        strengths = []
        if required_skills_score >= 80:
            strengths.append("Strong skill match for required technologies")
        if nice_to_have_score >= 60:
            strengths.append("Valuable nice-to-have skills present")
        if experience_score >= 85:
            strengths.append("Experience level aligns well with role")
        elif experience_score >= 70:
            strengths.append("Solid experience foundation")
        if seniority_score >= 80:
            strengths.append("Seniority level matches role expectations")
        return strengths

    def _generate_gaps(
        self, candidate_skills: List[str], required: List[str], nice_to_have: List[str]
    ) -> List[str]:
        """Generate list of skill gaps."""
        gaps = []
        candidate_skills_lower = [s.lower() for s in candidate_skills]

        missing_required = [
            s for s in required if s.lower() not in candidate_skills_lower
        ]
        if missing_required:
            gaps.append(f"Missing: {', '.join(missing_required[:2])}")

        return gaps

    def _generate_why_matched(
        self, candidate: Candidate, job: JobRequirement, skills: float, exp: float
    ) -> str:
        """Generate explanation of why candidate matched."""
        reasons = []
        if skills >= 70:
            reasons.append("strong technical skills alignment")
        if exp >= 70:
            reasons.append("relevant experience level")
        if candidate.years_experience >= job.min_years_experience:
            reasons.append(f"{candidate.years_experience} years exceeds minimum")

        if reasons:
            return f"Matched because: {', '.join(reasons)}."
        return "Candidate shows potential fit based on profile."

    def _generate_what_missing(
        self, candidate_skills: List[str], required: List[str], nice_to_have: List[str]
    ) -> str:
        """Generate explanation of what's missing."""
        candidate_skills_lower = [s.lower() for s in candidate_skills]
        missing = [s for s in required if s.lower() not in candidate_skills_lower]

        if missing:
            return f"Could strengthen with: {', '.join(missing[:2])}."
        return "Strong overall match with no critical gaps."


def match_candidates(
    candidates: List[Candidate], job: JobRequirement
) -> List[tuple]:
    """Convenience function to match candidates to a job."""
    matcher = CandidateMatcher()
    results = []

    for candidate in candidates:
        breakdown = matcher.calculate_match_score(candidate, job)
        results.append((candidate, breakdown))

    # Sort by score descending
    results.sort(key=lambda x: x[1].total_score, reverse=True)
    return results