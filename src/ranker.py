"""Ranker - ranks and filters candidates based on scores."""
from typing import List

from src.models import ScoredCandidate, Candidate, JobRequirement
from src.candidate_matcher import CandidateMatcher
from src.engagement_simulator import EngagementSimulator
from src.scoring import combine_scores
from src.config import (
    STRONG_RECOMMEND_THRESHOLD,
    RECOMMEND_THRESHOLD,
    CONSIDER_THRESHOLD,
)


class Ranker:
    """Ranks candidates based on match and interest scores."""

    def __init__(self):
        self.matcher = CandidateMatcher()
        self.engagement_simulator = EngagementSimulator()

    def rank_candidates(
        self,
        candidates: List[Candidate],
        job: JobRequirement,
        top_n: int = 15,
    ) -> List[ScoredCandidate]:
        """Rank candidates by combining match and interest scores."""
        scored_candidates = []

        for candidate in candidates:
            # Calculate match score
            match_breakdown = self.matcher.calculate_match_score(candidate, job)
            match_score = match_breakdown.total_score

            # Skip very low match scores early
            if match_score < 30:
                continue

            # Simulate engagement
            engagement_result = self.engagement_simulator.simulate_engagement(
                candidate, job
            )
            interest_score = engagement_result.final_interest_score

            # Combine scores
            final_score, recommendation = combine_scores(match_score, interest_score)

            scored_candidates.append(
                ScoredCandidate(
                    candidate=candidate,
                    match_score_breakdown=match_breakdown,
                    match_score=match_score,
                    interest_score=interest_score,
                    final_score=final_score,
                    recommendation=recommendation,
                    engagement_result=engagement_result,
                )
            )

        # Sort by final score descending
        scored_candidates.sort(key=lambda x: x.final_score, reverse=True)

        # Return top N
        return scored_candidates[:top_n]

    def get_top_candidates(
        self, scored: List[ScoredCandidate], category: str
    ) -> List[ScoredCandidate]:
        """Get candidates by recommendation category."""
        if category == "all":
            return scored
        elif category == "strong_recommend":
            return [c for c in scored if c.recommendation == "Strong Recommend"]
        elif category == "recommend":
            return [c for c in scored if c.recommendation == "Recommend"]
        elif category == "consider":
            return [c for c in scored if c.recommendation == "Consider"]
        else:
            return [c for c in scored if c.recommendation == "Low Priority"]

    def generate_summary(self, ranked: List[ScoredCandidate]) -> str:
        """Generate summary of ranked candidates."""
        if not ranked:
            return "No candidates found matching criteria."

        strong = sum(1 for c in ranked if c.recommendation == "Strong Recommend")
        recommend = sum(1 for c in ranked if c.recommendation == "Recommend")
        consider = sum(1 for c in ranked if c.recommendation == "Consider")
        low = sum(1 for c in ranked if c.recommendation == "Low Priority")

        summary = f"Found {len(ranked)} qualified candidates:\n"
        summary += f"- **{strong}** Strong Recommend\n"
        summary += f"- **{recommend}** Recommend\n"
        summary += f"- **{consider}** Consider\n"
        summary += f"- **{low}** Low Priority"

        return summary


def rank_candidates(
    candidates: List[Candidate], job: JobRequirement, top_n: int = 15
) -> List[ScoredCandidate]:
    """Convenience function to rank candidates."""
    ranker = Ranker()
    return ranker.rank_candidates(candidates, job, top_n)