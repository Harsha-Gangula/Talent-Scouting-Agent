"""Smoke tests for Talent Scouting Agent."""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


def test_imports():
    """Test that all modules can be imported."""
    print("Testing imports...")

    from src import config, models, agent
    from src import jd_parser, candidate_matcher, engagement_simulator
    from src import scoring, ranker, llm_client, data_loader, utils

    print("✓ All imports successful")
    return True


def test_config():
    """Test configuration loading."""
    print("Testing configuration...")

    from src.config import (
        MATCH_SCORE_WEIGHT,
        INTEREST_SCORE_WEIGHT,
        CANDIDATES_FILE,
    )

    assert MATCH_SCORE_WEIGHT == 0.65
    assert INTEREST_SCORE_WEIGHT == 0.35
    assert CANDIDATES_FILE.exists()

    print("✓ Configuration loaded correctly")
    return True


def test_data_loading():
    """Test candidate data loading."""
    print("Testing data loading...")

    from src.data_loader import load_candidates, load_sample_jobs

    candidates = load_candidates()
    assert len(candidates) > 0, "No candidates loaded"
    assert len(candidates) >= 25, f"Expected at least 25 candidates, got {len(candidates)}"

    jobs = load_sample_jobs()
    assert len(jobs) > 0, "No sample jobs loaded"

    print(f"✓ Loaded {len(candidates)} candidates and {len(jobs)} sample jobs")
    return True


def test_jd_parser():
    """Test JD parsing."""
    print("Testing JD parser...")

    from src.jd_parser import JDParser

    parser = JDParser()

    sample_jd = """
    Senior Software Engineer
    Location: San Francisco
    Required: Python, JavaScript, React
    Experience: 5+ years
    """

    requirements = parser.parse(sample_jd)

    assert requirements.required_skills, "No skills parsed"
    assert requirements.min_years_experience > 0, "No experience parsed"

    print(f"✓ Parsed JD: {requirements.required_skills}")
    return True


def test_candidate_matcher():
    """Test candidate matching."""
    print("Testing candidate matcher...")

    from src.data_loader import load_candidates
    from src.jd_parser import JDParser
    from src.candidate_matcher import CandidateMatcher

    candidates = load_candidates()[:5]
    parser = JDParser()
    job = parser.parse("Senior Python Engineer\nRequired: Python, React\nExperience: 5+ years")

    matcher = CandidateMatcher()
    for candidate in candidates:
        score = matcher.calculate_match_score(candidate, job)
        assert 0 <= score.total_score <= 100
        assert score.required_skills_score >= 0

    print(f"✓ Matched {len(candidates)} candidates")
    return True


def test_engagement_simulator():
    """Test engagement simulation."""
    print("Testing engagement simulation...")

    from src.data_loader import load_candidates
    from src.jd_parser import JDParser
    from src.engagement_simulator import EngagementSimulator

    candidates = load_candidates()[:3]
    parser = JDParser()
    job = parser.parse("Senior Python Engineer\nRequired: Python\nExperience: 5+ years")

    simulator = EngagementSimulator()
    for candidate in candidates:
        result = simulator.simulate_engagement(candidate, job)
        assert len(result.conversation) >= 2
        assert result.final_interest_score >= 0

    print(f"✓ Simulated engagement for {len(candidates)} candidates")
    return True


def test_ranker():
    """Test candidate ranking."""
    print("Testing ranker...")

    from src.data_loader import load_candidates
    from src.jd_parser import JDParser
    from src.ranker import Ranker

    candidates = load_candidates()
    parser = JDParser()
    job = parser.parse("Senior Python Engineer\nRequired: Python, React\nExperience: 5+ years")

    ranker = Ranker()
    ranked = ranker.rank_candidates(candidates, job, top_n=10)

    assert len(ranked) > 0
    assert len(ranked) <= 10
    assert ranked[0].final_score >= ranked[-1].final_score

    print(f"✓ Ranked {len(ranked)} candidates")
    return True


def test_full_workflow():
    """Test the full agent workflow."""
    print("Testing full workflow...")

    from src.agent import TalentScoutingAgent

    agent = TalentScoutingAgent()

    sample_jd = """
    Senior Full Stack Engineer
    Location: San Francisco, CA (Hybrid)
    Experience: 5+ years

    Required Skills:
    - Python or Java
    - JavaScript/TypeScript
    - React
    - Node.js
    - PostgreSQL

    Nice to Have:
    - AWS or GCP
    - Docker/Kubernetes

    Responsibilities:
    - Design and implement features
    - Mentor junior engineers
    """

    result = agent.run(sample_jd, top_n=10)

    assert result.job_description.parsed_requirements is not None
    assert len(result.ranked_candidates) > 0
    assert result.total_candidates_processed > 0

    # Check first candidate has all required fields
    top = result.ranked_candidates[0]
    assert top.match_score > 0
    assert top.interest_score > 0
    assert top.final_score > 0
    assert top.recommendation in ["Strong Recommend", "Recommend", "Consider", "Low Priority"]

    print(f"✓ Full workflow: {len(result.ranked_candidates)} candidates ranked")
    print(f"  Top candidate: {top.candidate.name} - Score: {top.final_score:.1f}")
    return True


def main():
    """Run all smoke tests."""
    print("=" * 50)
    print("Talent Scouting Agent - Smoke Tests")
    print("=" * 50)

    tests = [
        test_imports,
        test_config,
        test_data_loading,
        test_jd_parser,
        test_candidate_matcher,
        test_engagement_simulator,
        test_ranker,
        test_full_workflow,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"✗ {test.__name__} failed: {e}")
            failed += 1

    print("=" * 50)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 50)

    return failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)