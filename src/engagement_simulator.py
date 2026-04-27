"""Engagement Simulator - simulates recruiter-candidate conversations."""
from typing import List, Dict, Any

from src.models import (
    Candidate,
    JobRequirement,
    EngagementResult,
    ConversationTurn,
    InterestScoreBreakdown,
)
from src.llm_client import llm_client
from src.config import MAX_CONVERSATION_TURNS, MIN_CONVERSATION_TURNS


class EngagementSimulator:
    """Simulates candidate engagement through conversational turns."""

    def simulate_engagement(
        self, candidate: Candidate, job: JobRequirement
    ) -> EngagementResult:
        """Run full engagement simulation for a candidate."""
        candidate_dict = candidate.model_dump()
        job_dict = job.model_dump()

        # Generate initial outreach
        outreach_message = llm_client.generate_outreach(candidate_dict, job_dict)

        conversation = []
        conversation.append(
            ConversationTurn(turn_number=1, sender="recruiter", message=outreach_message)
        )

        # Simulate candidate responses
        num_turns = self._determine_turns(candidate, job)
        for turn in range(2, num_turns + 1):
            # Get last recruiter message
            last_msg = conversation[-1].message if conversation else ""

            # Generate candidate response
            candidate_response = llm_client.simulate_response(
                candidate_dict, last_msg, job_dict, turn
            )
            conversation.append(
                ConversationTurn(
                    turn_number=turn, sender="candidate", message=candidate_response
                )
            )

            # If candidate shows low interest, we can end early
            if self._is_closing_response(candidate_response) and turn >= MIN_CONVERSATION_TURNS:
                break

        # Calculate interest score
        interest_breakdown = self._calculate_interest_score(
            conversation, candidate, job
        )

        return EngagementResult(
            candidate_id=candidate.id,
            conversation=conversation,
            interest_score_breakdown=interest_breakdown,
            final_interest_score=interest_breakdown.total_score,
        )

    def _determine_turns(self, candidate: Candidate, job: JobRequirement) -> int:
        """Determine how many conversation turns to simulate."""
        # Base on candidate openness
        availability = candidate.availability
        work_pref = candidate.work_preference
        job_work_mode = job.work_mode

        base_turns = MIN_CONVERSATION_TURNS

        # Increase turns for interested candidates
        if availability in ["immediately", "2_weeks"]:
            base_turns += 1
        if work_pref == job_work_mode or job_work_mode == "hybrid":
            base_turns += 1

        return min(base_turns, MAX_CONVERSATION_TURNS)

    def _is_closing_response(self, message: str) -> bool:
        """Check if message indicates conversation is closing."""
        closing_phrases = [
            "not the right fit",
            "not interested",
            "not looking",
            "no thanks",
            "keep in touch",
            "think about it",
            "not ready",
            "good luck",
        ]
        message_lower = message.lower()
        return any(phrase in message_lower for phrase in closing_phrases)

    def _calculate_interest_score(
        self,
        conversation: List[ConversationTurn],
        candidate: Candidate,
        job: JobRequirement,
    ) -> InterestScoreBreakdown:
        """Calculate interest score based on conversation and candidate profile."""
        # Analyze conversation for positivity
        response_positivity = self._analyze_response_positivity(conversation)
        engagement_quality = self._analyze_engagement_quality(conversation)
        openness_to_move = self._analyze_openness(conversation)

        # Role relevance based on candidate interests
        role_relevance = self._calculate_role_relevance(candidate, job)

        # Location/work mode fit
        location_fit = self._calculate_location_fit(candidate, job)

        # Salary alignment
        salary_alignment = self._calculate_salary_alignment(candidate, job)

        # Availability score
        availability_score = self._calculate_availability_score(candidate)

        # Calculate weighted total
        total = (
            response_positivity * 0.15
            + role_relevance * 0.15
            + location_fit * 0.15
            + salary_alignment * 0.1
            + availability_score * 0.2
            + engagement_quality * 0.15
            + openness_to_move * 0.1
        )

        return InterestScoreBreakdown(
            response_positivity=response_positivity,
            role_relevance=role_relevance,
            location_fit=location_fit,
            salary_alignment=salary_alignment,
            availability_score=availability_score,
            engagement_quality=engagement_quality,
            openness_to_move=openness_to_move,
            total_score=round(total, 1),
        )

    def _analyze_response_positivity(self, conversation: List[ConversationTurn]) -> float:
        """Analyze positivity of candidate responses."""
        positive_words = [
            "interested",
            "excited",
            "great",
            "love",
            "definitely",
            "sure",
            "happy",
            "eager",
            "curious",
            "sounds good",
            "promising",
            "interesting",
        ]
        negative_words = [
            "not interested",
            "no thanks",
            "not looking",
            "not right",
            "pass",
            "declining",
            "not sure",
            "uncertain",
        ]

        candidate_responses = [
            turn.message
            for turn in conversation
            if turn.sender == "candidate"
        ]

        if not candidate_responses:
            return 50.0

        positive_count = 0
        negative_count = 0

        for response in candidate_responses:
            response_lower = response.lower()
            positive_count += sum(1 for word in positive_words if word in response_lower)
            negative_count += sum(1 for word in negative_words if word in response_lower)

        # Calculate score
        total_phrases = positive_count + negative_count
        if total_phrases == 0:
            return 50.0

        positivity_ratio = positive_count / (positive_count + negative_count + 1)
        return min(100.0, 50.0 + positivity_ratio * 50)

    def _analyze_engagement_quality(self, conversation: List[ConversationTurn]) -> float:
        """Analyze quality of engagement (length, depth of responses)."""
        candidate_responses = [
            turn.message
            for turn in conversation
            if turn.sender == "candidate"
        ]

        if not candidate_responses:
            return 30.0

        # Score based on response engagement
        avg_length = sum(len(r.split()) for r in candidate_responses) / len(
            candidate_responses
        )

        if avg_length >= 15:
            return 100.0
        elif avg_length >= 10:
            return 80.0
        elif avg_length >= 7:
            return 60.0
        else:
            return 40.0

    def _analyze_openness(self, conversation: List[ConversationTurn]) -> float:
        """Analyze candidate's openness to move forward."""
        candidate_responses = [
            turn.message
            for turn in conversation
            if turn.sender == "candidate"
        ]

        if not candidate_responses:
            return 50.0

        last_response = candidate_responses[-1].lower()

        # Positive signals
        if any(phrase in last_response for phrase in [
            "ready to move forward",
            "interested in proceeding",
            "let's move forward",
            "schedule",
            "next step",
            "excited",
        ]):
            return 100.0

        if any(phrase in last_response for phrase in [
            "interested",
            "definitely",
            "sounds great",
            "love to",
            "eager",
        ]):
            return 85.0

        if any(phrase in last_response for phrase in [
            "curious",
            "more information",
            "tell me more",
            "interested but",
        ]):
            return 65.0

        if any(phrase in last_response for phrase in [
            "not sure",
            "think about",
            "need to consider",
            "not right now",
        ]):
            return 35.0

        if any(phrase in last_response for phrase in [
            "not interested",
            "not looking",
            "no thanks",
        ]):
            return 15.0

        return 55.0

    def _calculate_role_relevance(self, candidate: Candidate, job: JobRequirement) -> float:
        """Calculate how relevant the role is to candidate's interests."""
        candidate_interests = [i.lower() for i in candidate.career_interests]
        preferred_roles = [r.lower() for r in candidate.preferred_roles]
        job_title = job.role_title.lower()
        job_domain = job.domain.lower()

        score = 50.0  # base

        # Check career interests alignment
        if candidate_interests:
            interest_match = sum(
                1 for interest in candidate_interests
                if interest in job_title or interest in job_domain
            )
            score += min(25.0, interest_match * 12.5)

        # Check preferred roles
        if preferred_roles:
            role_match = sum(
                1 for role in preferred_roles
                if role in job_title
            )
            score += min(25.0, role_match * 12.5)

        return min(100.0, score)

    def _calculate_location_fit(self, candidate: Candidate, job: JobRequirement) -> float:
        """Calculate location and work mode fit."""
        score = 50.0

        # Work mode compatibility
        if candidate.work_preference == job.work_mode:
            score += 25.0
        elif job.work_mode == "hybrid":
            score += 15.0
        elif candidate.work_preference == "remote":
            score += 20.0

        # Location match
        cand_loc = candidate.location.lower()
        job_loc = (job.location or "").lower()

        if "remote" in job_loc or candidate.work_preference == "remote":
            score += 25.0
        elif cand_loc == job_loc:
            score += 25.0
        else:
            # Check for same region
            if any(hub in cand_loc for hub in ["san francisco", "sf", "bay area"]) and \
               any(hub in job_loc for hub in ["san francisco", "sf", "bay area"]):
                score += 20.0
            elif any(hub in cand_loc for hub in ["new york", "nyc"]) and \
                 any(hub in job_loc for hub in ["new york", "nyc"]):
                score += 20.0

        return min(100.0, score)

    def _calculate_salary_alignment(self, candidate: Candidate, job: JobRequirement) -> float:
        """Calculate salary alignment score."""
        if not candidate.salary_expectation or not job.salary_range:
            return 70.0  # neutral if not specified

        # Simple parsing of salary expectations
        cand_salary = candidate.salary_expectation.lower()
        job_salary = (job.salary_range or "").lower()

        # Extract numbers (in thousands)
        import re
        cand_nums = re.findall(r"\d+", cand_salary)
        job_nums = re.findall(r"\d+", job_salary)

        if not cand_nums or not job_nums:
            return 70.0

        try:
            cand_k = int(cand_nums[0])
            job_k = int(job_nums[0])

            if cand_k <= job_k:
                return 100.0
            elif cand_k <= job_k + 20:
                return 75.0
            else:
                return 50.0
        except:
            return 70.0

    def _calculate_availability_score(self, candidate: Candidate) -> float:
        """Calculate score based on candidate availability."""
        availability = candidate.availability

        availability_scores = {
            "immediately": 100.0,
            "2_weeks": 90.0,
            "1_month": 75.0,
            "3_months": 50.0,
            "not-looking": 25.0,
        }

        return availability_scores.get(availability, 50.0)


def simulate_engagement(
    candidate: Candidate, job: JobRequirement
) -> EngagementResult:
    """Convenience function to simulate engagement."""
    simulator = EngagementSimulator()
    return simulator.simulate_engagement(candidate, job)