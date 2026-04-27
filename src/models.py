"""Data models for Talent Scouting Agent."""
from typing import Optional, List
from pydantic import BaseModel, Field


class Candidate(BaseModel):
    """Candidate profile model."""
    id: str
    name: str
    title: str
    location: str
    skills: List[str] = Field(default_factory=list)
    years_experience: int
    education: str
    current_company: str
    industry_experience: List[str] = Field(default_factory=list)
    career_interests: List[str] = Field(default_factory=list)
    preferred_roles: List[str] = Field(default_factory=list)
    work_preference: str  # remote, hybrid, onsite
    salary_expectation: Optional[str] = None
    availability: str  # immediately, 2_weeks, 1_month, 3_months, not-looking
    summary: str
    likely_interest_signals: List[str] = Field(default_factory=list)


class JobRequirement(BaseModel):
    """Parsed job requirements from JD."""
    role_title: str
    seniority: str  # junior, mid, senior, lead, principal
    required_skills: List[str] = Field(default_factory=list)
    nice_to_have_skills: List[str] = Field(default_factory=list)
    min_years_experience: int
    preferred_education: Optional[str] = None
    location: Optional[str] = None
    work_mode: str  # remote, hybrid, onsite
    domain: str
    responsibilities: List[str] = Field(default_factory=list)
    salary_range: Optional[str] = None


class MatchScoreBreakdown(BaseModel):
    """Breakdown of match score components."""
    required_skills_score: float = 0.0
    nice_to_have_score: float = 0.0
    experience_score: float = 0.0
    seniority_score: float = 0.0
    location_score: float = 0.0
    education_score: float = 0.0
    total_score: float = 0.0
    strengths: List[str] = Field(default_factory=list)
    gaps: List[str] = Field(default_factory=list)
    why_matched: str = ""
    what_missing: str = ""


class InterestScoreBreakdown(BaseModel):
    """Breakdown of interest score components."""
    response_positivity: float = 0.0
    role_relevance: float = 0.0
    location_fit: float = 0.0
    salary_alignment: float = 0.0
    availability_score: float = 0.0
    engagement_quality: float = 0.0
    openness_to_move: float = 0.0
    total_score: float = 0.0


class ConversationTurn(BaseModel):
    """Single turn in engagement conversation."""
    turn_number: int
    sender: str  # recruiter or candidate
    message: str
    timestamp: Optional[str] = None


class EngagementResult(BaseModel):
    """Result of engagement simulation."""
    candidate_id: str
    conversation: List[ConversationTurn] = Field(default_factory=list)
    interest_score_breakdown: InterestScoreBreakdown = Field(
        default_factory=InterestScoreBreakdown
    )
    final_interest_score: float = 0.0


class ScoredCandidate(BaseModel):
    """Candidate with all scoring data."""
    candidate: Candidate
    match_score_breakdown: MatchScoreBreakdown = Field(
        default_factory=MatchScoreBreakdown
    )
    match_score: float = 0.0
    interest_score: float = 0.0
    final_score: float = 0.0
    recommendation: str = ""  # Strong Recommend, Recommend, Consider, Low Priority
    engagement_result: Optional[EngagementResult] = None


class JDInput(BaseModel):
    """Job description input from user."""
    raw_text: str
    parsed_requirements: Optional[JobRequirement] = None


class ShortlistOutput(BaseModel):
    """Final shortlist output for recruiter."""
    job_description: JDInput
    ranked_candidates: List[ScoredCandidate] = Field(default_factory=list)
    total_candidates_processed: int = 0
    summary: str = ""