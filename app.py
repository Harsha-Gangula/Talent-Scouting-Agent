"""Talent Scouting Agent - Streamlit UI."""
import streamlit as st
from typing import Optional

from src.agent import TalentScoutingAgent, create_agent
from src.models import ShortlistOutput, ScoredCandidate, JDInput
from src.data_loader import load_sample_jobs
from src.utils import (
    format_list_display,
    get_availability_label,
    get_work_preference_label,
    truncate_text,
)
from src.scoring import get_score_color, get_score_label

# Page configuration
st.set_page_config(
    page_title="AI Talent Scouting Agent for DeccanAI",
    page_icon="👔",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1e3a5f;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: 600;
        color: #2c5282;
        margin-top: 1rem;
    }
    .score-card {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #f7fafc;
    }
    .metric-box {
        padding: 0.75rem;
        border-radius: 0.5rem;
        text-align: center;
    }
    .stButton > button {
        width: 100%;
    }
    .conversation-box {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 0.5rem;
    }
    .recruiter-msg {
        background-color: #ebf8ff;
        border-left: 4px solid #3182ce;
    }
    .candidate-msg {
        background-color: #f0fff4;
        border-left: 4px solid #38a169;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables."""
    if "agent" not in st.session_state:
        st.session_state.agent = create_agent()
    if "results" not in st.session_state:
        st.session_state.results = None
    if "current_tab" not in st.session_state:
        st.session_state.current_tab = "Job Description Input"


def render_header():
    """Render the main header."""
    st.markdown(
        '<div class="main-header">👔 AI Talent Scouting Agent for DeccanAI</div>', unsafe_allow_html=True
    )
    st.markdown(
        "AI-powered candidate discovery, engagement, and ranking for recruiters"
    )
    st.markdown("---")


def render_jd_input_tab(agent: TalentScoutingAgent):
    """Render the Job Description Input tab."""
    st.markdown("### 📋 Job Description Input")

    # Sample jobs dropdown
    sample_jobs = load_sample_jobs()
    use_sample = st.checkbox("Use a sample job description", value=False)

    jd_text = ""

    if use_sample and sample_jobs:
        job_options = {job["title"]: job["raw_text"] for job in sample_jobs}
        selected_job = st.selectbox("Select a sample job:", list(job_options.keys()))
        jd_text = job_options[selected_job]
        st.text_area(
            "Job Description",
            value=jd_text,
            height=300,
            disabled=True,
            key="jd_input_disabled",
        )
    else:
        jd_text = st.text_area(
            "Paste your job description here:",
            height=300,
            placeholder="""Example:
Senior Software Engineer
Location: San Francisco, CA
Experience: 5+ years

Required Skills:
- Python, JavaScript, React
- Node.js, PostgreSQL
- REST APIs

Nice to Have:
- AWS, Docker
- Machine Learning

Responsibilities:
- Design and implement features
- Mentor junior engineers
- Collaborate with product team
""",
        )

    # Analyze button
    col1, col2, col3 = st.columns([1, 1, 2])
    with col1:
        analyze_button = st.button("🔍 Analyze Job & Find Candidates", type="primary")

    with col2:
        top_n = st.number_input("Max candidates:", min_value=5, max_value=40, value=15)

    return analyze_button, jd_text, top_n


def render_parsed_requirements(results: ShortlistOutput):
    """Render parsed requirements tab."""
    st.markdown("### 📊 Parsed Job Requirements")

    if not results or not results.job_description.parsed_requirements:
        st.info("No job description parsed yet. Go to the first tab to input a JD.")
        return

    req = results.job_description.parsed_requirements

    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Role", req.role_title)
    with col2:
        st.metric("Seniority", req.seniority.title())
    with col3:
        st.metric("Experience", f"{req.min_years_experience}+ years")
    with col4:
        st.metric("Work Mode", req.work_mode.title())

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Location", req.location or "Not specified")
    with col2:
        st.metric("Domain", req.domain)
    with col3:
        st.metric("Salary Range", req.salary_range or "Not specified")

    # Skills
    st.markdown("#### Required Skills")
    if req.required_skills:
        skills_html = " ".join(
            f'<span style="background-color: #3182ce; color: white; padding: 4px 12px; '
            f'border-radius: 15px; margin-right: 8px; display: inline-block;">{s}</span>'
            for s in req.required_skills
        )
        st.markdown(skills_html, unsafe_allow_html=True)
    else:
        st.write("None specified")

    st.markdown("#### Nice-to-Have Skills")
    if req.nice_to_have_skills:
        skills_html = " ".join(
            f'<span style="background-color: #718096; color: white; padding: 4px 12px; '
            f'border-radius: 15px; margin-right: 8px; display: inline-block;">{s}</span>'
            for s in req.nice_to_have_skills
        )
        st.markdown(skills_html, unsafe_allow_html=True)
    else:
        st.write("None specified")

    # Responsibilities
    if req.responsibilities:
        st.markdown("#### Key Responsibilities")
        for resp in req.responsibilities:
            st.markdown(f"- {resp}")


def render_candidate_matching_tab(results: ShortlistOutput):
    """Render candidate matching tab."""
    st.markdown("### 🔎 Candidate Matching")

    if not results or not results.ranked_candidates:
        st.info("No candidates matched yet. Run the analysis first.")
        return

    # Filter options
    col1, col2 = st.columns(2)
    with col1:
        filter_rec = st.selectbox(
            "Filter by recommendation:",
            ["all", "strong_recommend", "recommend", "consider", "low_priority"],
            format_func=lambda x: {
                "all": "All Candidates",
                "strong_recommend": "Strong Recommend",
                "recommend": "Recommend",
                "consider": "Consider",
                "low_priority": "Low Priority",
            }[x],
        )

    # Apply filter
    filtered = results.ranked_candidates
    if filter_rec != "all":
        filtered = [
            c
            for c in results.ranked_candidates
            if c.recommendation.replace(" ", "").lower() == filter_rec
        ]

    st.markdown(f"**{len(filtered)} candidates found**")

    # Display candidates
    for i, scored in enumerate(filtered):
        candidate = scored.candidate
        with st.expander(
            f"{i+1}. {candidate.name} - {candidate.title} | "
            f"Match: {scored.match_score:.0f} | Interest: {scored.interest_score:.0f} | "
            f"Final: {scored.final_score:.0f} | {scored.recommendation}"
        ):
            # Basic info
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.markdown(f"**Location:** {candidate.location}")
            with col2:
                st.markdown(f"**Company:** {candidate.current_company}")
            with col3:
                st.markdown(f"**Experience:** {candidate.years_experience} years")
            with col4:
                st.markdown(f"**Work Pref:** {get_work_preference_label(candidate.work_preference)}")

            # Skills
            st.markdown("**Skills:**")
            skills_html = " ".join(
                f'<span style="background-color: #e2e8f0; color: #2d3748; padding: 2px 8px; '
                f'border-radius: 10px; margin-right: 4px; font-size: 0.85rem;">{s}</span>'
                for s in candidate.skills[:10]
            )
            st.markdown(skills_html, unsafe_allow_html=True)

            # Match breakdown
            st.markdown("#### Match Score Breakdown")
            breakdown = scored.match_score_breakdown
            col1, col2, col3, col4, col5, col6 = st.columns(6)
            with col1:
                st.metric("Required Skills", f"{breakdown.required_skills_score:.0f}")
            with col2:
                st.metric("Nice-to-Have", f"{breakdown.nice_to_have_score:.0f}")
            with col3:
                st.metric("Experience", f"{breakdown.experience_score:.0f}")
            with col4:
                st.metric("Seniority", f"{breakdown.seniority_score:.0f}")
            with col5:
                st.metric("Location", f"{breakdown.location_score:.0f}")
            with col6:
                st.metric("Education", f"{breakdown.education_score:.0f}")

            # Strengths and gaps
            if breakdown.strengths:
                st.markdown("**Strengths:**")
                for s in breakdown.strengths:
                    st.markdown(f"- {s}")

            if breakdown.gaps:
                st.markdown("**Gaps:**")
                for g in breakdown.gaps:
                    st.markdown(f"- {g}")

            st.markdown(f"_{breakdown.why_matched}_")


def render_engagement_tab(results: ShortlistOutput):
    """Render engagement simulation tab."""
    st.markdown("### 💬 Engagement Simulation")

    if not results or not results.ranked_candidates:
        st.info("No engagement data yet. Run the analysis first.")
        return

    # Select candidate to view
    candidate_options = {
        f"{c.candidate.name} ({c.candidate.title})": c
        for c in results.ranked_candidates[:10]
    }
    selected = st.selectbox(
        "Select candidate to view conversation:",
        list(candidate_options.keys()),
    )

    if selected and candidate_options[selected]:
        scored = candidate_options[selected]
        engagement = scored.engagement_result

        if not engagement:
            st.info("No engagement data for this candidate.")
            return

        # Show conversation
        st.markdown("#### Conversation Transcript")

        for turn in engagement.conversation:
            if turn.sender == "recruiter":
                st.markdown(
                    f'<div class="conversation-box recruiter-msg">'
                    f'<strong>👤 Recruiter (Turn {turn.turn_number}):</strong><br>'
                    f'{turn.message}</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f'<div class="conversation-box candidate-msg">'
                    f'<strong>🙋 {scored.candidate.name} (Turn {turn.turn_number}):</strong><br>'
                    f'{turn.message}</div>',
                    unsafe_allow_html=True,
                )

        # Interest score breakdown
        st.markdown("#### Interest Score Breakdown")
        interest = engagement.interest_score_breakdown

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Response Positivity", f"{interest.response_positivity:.0f}")
        with col2:
            st.metric("Role Relevance", f"{interest.role_relevance:.0f}")
        with col3:
            st.metric("Location Fit", f"{interest.location_fit:.0f}")
        with col4:
            st.metric("Availability", f"{interest.availability_score:.0f}")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Salary Alignment", f"{interest.salary_alignment:.0f}")
        with col2:
            st.metric("Engagement Quality", f"{interest.engagement_quality:.0f}")
        with col3:
            st.metric("Openness to Move", f"{interest.openness_to_move:.0f}")

        st.markdown(f"**Total Interest Score: {engagement.final_interest_score:.0f}/100**")


def render_shortlist_tab(results: ShortlistOutput):
    """Render final shortlist tab."""
    st.markdown("### 🏆 Final Shortlist")

    if not results or not results.ranked_candidates:
        st.info("No shortlist yet. Run the analysis first.")
        return

    # Summary
    st.markdown(results.summary)

    # Summary metrics
    strong = sum(1 for c in results.ranked_candidates if c.recommendation == "Strong Recommend")
    recommend = sum(1 for c in results.ranked_candidates if c.recommendation == "Recommend")
    consider = sum(1 for c in results.ranked_candidates if c.recommendation == "Consider")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Candidates", len(results.ranked_candidates))
    with col2:
        st.metric("Strong Recommend", strong, delta_color="normal")
    with col3:
        st.metric("Recommend", recommend, delta_color="normal")
    with col4:
        st.metric("Consider", consider, delta_color="normal")

    st.markdown("---")

    # Ranked list
    for i, scored in enumerate(results.ranked_candidates):
        candidate = scored.candidate

        # Color coding
        if scored.recommendation == "Strong Recommend":
            color = "🟢"
        elif scored.recommendation == "Recommend":
            color = "🔵"
        elif scored.recommendation == "Consider":
            color = "🟠"
        else:
            color = "🔴"

        st.markdown(
            f"### {color} #{i+1} {candidate.name} - {scored.recommendation}"
        )

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown(f"**Title:** {candidate.title}")
        with col2:
            st.markdown(f"**Location:** {candidate.location}")
        with col3:
            st.markdown(f"**Company:** {candidate.current_company}")
        with col4:
            st.markdown(f"**Availability:** {get_availability_label(candidate.availability)}")

        # Scores
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(
                f"<div style='background-color: #c6f6d5; padding: 10px; border-radius: 5px; text-align: center;'>"
                f"<strong>Match Score</strong><br><span style='font-size: 1.5rem;'>{scored.match_score:.0f}</span>/100</div>",
                unsafe_allow_html=True,
            )
        with col2:
            st.markdown(
                f"<div style='background-color: #bee3f8; padding: 10px; border-radius: 5px; text-align: center;'>"
                f"<strong>Interest Score</strong><br><span style='font-size: 1.5rem;'>{scored.interest_score:.0f}</span>/100</div>",
                unsafe_allow_html=True,
            )
        with col3:
            st.markdown(
                f"<div style='background-color: #faf089; padding: 10px; border-radius: 5px; text-align: center;'>"
                f"<strong>Final Score</strong><br><span style='font-size: 1.5rem;'>{scored.final_score:.0f}</span>/100</div>",
                unsafe_allow_html=True,
            )

        # Skills
        st.markdown(f"**Skills:** {format_list_display(candidate.skills, 8)}")

        # Summary
        st.markdown(f"_{candidate.summary}_")

        st.markdown("---")

    # Next steps
    st.markdown("### 📌 Recommended Next Steps")

    top_candidates = [c for c in results.ranked_candidates if c.recommendation == "Strong Recommend"]

    if top_candidates:
        st.markdown("""
        1. **Priority Outreach**: Contact the top 3 Strong Recommend candidates immediately
        2. **Personalize Messages**: Use the conversation transcripts as inspiration for personalized outreach
        3. **Schedule Calls**: Focus on candidates with high Interest Scores who showed openness
        4. **Review Gaps**: For Recommend candidates, address skill gaps in initial conversations
        """)

        st.markdown("#### Priority Contacts")
        for i, scored in enumerate(top_candidates[:3]):
            candidate = scored.candidate
            st.markdown(
                f"{i+1}. **{candidate.name}** - {candidate.title} at {candidate.current_company} "
                f"(Score: {scored.final_score:.0f})"
            )
    else:
        st.markdown("No strong recommendations yet. Consider broadening the search criteria.")


def render_architecture_tab():
    """Render architecture/about tab."""
    st.markdown("### 🏗️ Architecture")

    st.markdown("""
    #### System Overview

    The Talent Scouting Agent is a modular AI system that helps recruiters discover, evaluate, and rank candidates.

    #### Core Modules

    | Module | Responsibility |
    |--------|----------------|
    | `jd_parser.py` | Parses raw job descriptions into structured requirements |
    | `candidate_matcher.py` | Calculates match scores based on skills, experience, location |
    | `engagement_simulator.py` | Simulates recruiter-candidate conversations |
    | `scoring.py` | Combines match and interest scores |
    | `ranker.py` | Ranks and filters candidates |
    | `llm_client.py` | LLM integration with deterministic fallback |

    #### Scoring Methodology

    **Match Score (65% weight):**
    - Required skills: 40%
    - Nice-to-have skills: 15%
    - Experience: 20%
    - Seniority: 10%
    - Location/Work mode: 8%
    - Education: 7%

    **Interest Score (35% weight):**
    - Response positivity: 15%
    - Role relevance: 15%
    - Location fit: 15%
    - Salary alignment: 10%
    - Availability: 20%
    - Engagement quality: 15%
    - Openness to move: 10%

    #### Design Decisions

    - **Deterministic scoring**: Scores are reproducible for demo reliability
    - **LLM fallback**: Works without API key using rule-based logic
    - **Controlled dataset**: 38 synthetic candidate profiles for consistent demos
    - **Modular architecture**: Easy to swap components
    """)

    st.markdown("### ℹ️ About")

    st.markdown("""
    **AI-Powered Talent Scouting & Engagement Agent for DeccanAI**

    A hackathon-ready prototype for AI-assisted recruiting.

    - **Version**: 1.0.0
    - **Tech Stack**: Python, Streamlit, Pydantic
    - **Data**: Local JSON files (no external APIs required)
    - **LLM**: Optional OpenAI integration with deterministic fallback

    Built for demo reliability and recruiter trust.
    """)


def main():
    """Main application entry point."""
    init_session_state()
    render_header()

    # Create tabs
    tabs = st.tabs([
        "📋 Job Description Input",
        "📊 Parsed Requirements",
        "🔎 Candidate Matching",
        "💬 Engagement Simulation",
        "🏆 Final Shortlist",
        "🏗️ Architecture / About",
    ])

    # Tab 0: JD Input
    with tabs[0]:
        analyze_button, jd_text, top_n = render_jd_input_tab(st.session_state.agent)

        if analyze_button and jd_text.strip():
            with st.spinner("Analyzing job description and matching candidates..."):
                try:
                    results = st.session_state.agent.run(jd_text, top_n)
                    st.session_state.results = results
                    st.success(f"Analysis complete! Found {len(results.ranked_candidates)} candidates.")
                except Exception as e:
                    st.error(f"Error during analysis: {str(e)}")

    # Tab 1: Parsed Requirements
    with tabs[1]:
        render_parsed_requirements(st.session_state.results)

    # Tab 2: Candidate Matching
    with tabs[2]:
        render_candidate_matching_tab(st.session_state.results)

    # Tab 3: Engagement
    with tabs[3]:
        render_engagement_tab(st.session_state.results)

    # Tab 4: Shortlist
    with tabs[4]:
        render_shortlist_tab(st.session_state.results)

    # Tab 5: Architecture
    with tabs[5]:
        render_architecture_tab()


if __name__ == "__main__":
    main()