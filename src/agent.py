"""Main Talent Scouting Agent - orchestrates the entire workflow."""
from typing import List, Optional

from src.models import (
    Candidate,
    JobRequirement,
    JDInput,
    ScoredCandidate,
    ShortlistOutput,
)
from src.jd_parser import JDParser
from src.data_loader import load_candidates
from src.ranker import Ranker
from src.scoring import get_score_color, get_score_label


class TalentScoutingAgent:
    """Main agent that orchestrates the talent scouting workflow."""

    def __init__(self):
        self.parser = JDParser()
        self.ranker = Ranker()

    def run(
        self,
        jd_text: str,
        top_n: int = 15,
    ) -> ShortlistOutput:
        """Run the full talent scouting workflow."""
        # Step 1: Parse JD
        jd_input = JDInput(raw_text=jd_text)
        parsed_requirements = self.parser.parse(jd_text)
        jd_input.parsed_requirements = parsed_requirements

        # Step 2: Load candidates
        candidates = load_candidates()
        if not candidates:
            return ShortlistOutput(
                job_description=jd_input,
                ranked_candidates=[],
                total_candidates_processed=0,
                summary="Error: No candidate data found. Please check data/candidates.json",
            )

        # Step 3: Rank candidates
        ranked_candidates = self.ranker.rank_candidates(
            candidates, parsed_requirements, top_n
        )

        # Step 4: Generate summary
        summary = self.ranker.generate_summary(ranked_candidates)

        return ShortlistOutput(
            job_description=jd_input,
            ranked_candidates=ranked_candidates,
            total_candidates_processed=len(candidates),
            summary=summary,
        )

    def get_candidate_details(self, scored: ScoredCandidate) -> dict:
        """Get detailed information about a scored candidate."""
        candidate = scored.candidate

        return {
            "id": candidate.id,
            "name": candidate.name,
            "title": candidate.title,
            "location": candidate.location,
            "company": candidate.current_company,
            "experience": f"{candidate.years_experience} years",
            "skills": candidate.skills,
            "education": candidate.education,
            "match_score": scored.match_score,
            "interest_score": scored.interest_score,
            "final_score": scored.final_score,
            "recommendation": scored.recommendation,
            "match_breakdown": scored.match_score_breakdown.model_dump(),
            "engagement": (
                scored.engagement_result.model_dump()
                if scored.engagement_result
                else None
            ),
        }


def create_agent() -> TalentScoutingAgent:
    """Factory function to create the agent."""
    return TalentScoutingAgent()