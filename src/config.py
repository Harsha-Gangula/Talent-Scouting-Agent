"""Configuration management for Talent Scouting Agent."""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
CANDIDATES_FILE = DATA_DIR / "candidates.json"
SAMPLE_JOBS_FILE = DATA_DIR / "sample_jobs.json"
SAMPLE_OUTPUTS_FILE = DATA_DIR / "sample_outputs.json"

# LLM Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.7"))

# Scoring weights
MATCH_SCORE_WEIGHT = 0.65
INTEREST_SCORE_WEIGHT = 0.35

# Engagement settings
MAX_CONVERSATION_TURNS = 4
MIN_CONVERSATION_TURNS = 2

# Matching thresholds
STRONG_RECOMMEND_THRESHOLD = 80
RECOMMEND_THRESHOLD = 65
CONSIDER_THRESHOLD = 50

# Skill matching weights
REQUIRED_SKILLS_WEIGHT = 40
NICE_TO_HAVE_SKILLS_WEIGHT = 15
EXPERIENCE_WEIGHT = 20
SENIORITY_WEIGHT = 10
LOCATION_WEIGHT = 8
EDUCATION_WEIGHT = 7