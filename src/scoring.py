"""Scoring utilities - combines match and interest scores."""
from src.config import MATCH_SCORE_WEIGHT, INTEREST_SCORE_WEIGHT
from src.models import MatchScoreBreakdown, InterestScoreBreakdown


def combine_scores(
    match_score: float, interest_score: float
) -> tuple[float, str]:
    """Combine match and interest scores into final score and recommendation."""
    final_score = (
        match_score * MATCH_SCORE_WEIGHT + interest_score * INTEREST_SCORE_WEIGHT
    )
    final_score = round(final_score, 1)

    # Determine recommendation
    if final_score >= 80:
        recommendation = "Strong Recommend"
    elif final_score >= 65:
        recommendation = "Recommend"
    elif final_score >= 50:
        recommendation = "Consider"
    else:
        recommendation = "Low Priority"

    return final_score, recommendation


def get_score_color(score: float) -> str:
    """Get color for score display."""
    if score >= 80:
        return "green"
    elif score >= 65:
        return "blue"
    elif score >= 50:
        return "orange"
    else:
        return "red"


def get_score_label(score: float) -> str:
    """Get label for score."""
    if score >= 80:
        return "Excellent"
    elif score >= 65:
        return "Good"
    elif score >= 50:
        return "Fair"
    else:
        return "Needs Improvement"


def format_score_breakdown(
    match_breakdown: MatchScoreBreakdown, interest_breakdown: InterestScoreBreakdown
) -> str:
    """Format score breakdown for display."""
    lines = []
    lines.append("### Match Score Breakdown")
    lines.append(f"- **Required Skills:** {match_breakdown.required_skills_score:.0f}/100")
    lines.append(f"- **Nice-to-Have Skills:** {match_breakdown.nice_to_have_score:.0f}/100")
    lines.append(f"- **Experience:** {match_breakdown.experience_score:.0f}/100")
    lines.append(f"- **Seniority:** {match_breakdown.seniority_score:.0f}/100")
    lines.append(f"- **Location:** {match_breakdown.location_score:.0f}/100")
    lines.append(f"- **Education:** {match_breakdown.education_score:.0f}/100")
    lines.append(f"- **Total Match:** {match_breakdown.total_score:.0f}/100")
    lines.append("")
    lines.append("### Interest Score Breakdown")
    lines.append(f"- **Response Positivity:** {interest_breakdown.response_positivity:.0f}/100")
    lines.append(f"- **Role Relevance:** {interest_breakdown.role_relevance:.0f}/100")
    lines.append(f"- **Location Fit:** {interest_breakdown.location_fit:.0f}/100")
    lines.append(f"- **Salary Alignment:** {interest_breakdown.salary_alignment:.0f}/100")
    lines.append(f"- **Availability:** {interest_breakdown.availability_score:.0f}/100")
    lines.append(f"- **Engagement Quality:** {interest_breakdown.engagement_quality:.0f}/100")
    lines.append(f"- **Openness to Move:** {interest_breakdown.openness_to_move:.0f}/100")
    lines.append(f"- **Total Interest:** {interest_breakdown.total_score:.0f}/100")

    return "\n".join(lines)