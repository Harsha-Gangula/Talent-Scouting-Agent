# AI-Powered Talent Scouting & Engagement Agent

A prototype for AI-assisted recruiting that discovers matching candidates, engages them conversationally, and outputs a ranked shortlist scored on Match Score and Interest Score.

## 🎯 Features

- **JD Parsing**: Extracts structured requirements from raw job descriptions
- **Candidate Matching**: Calculates explainable match scores (0-100) based on skills, experience, location, seniority
- **Engagement Simulation**: Simulates recruiter-candidate conversations (2-4 turns)
- **Interest Scoring**: Evaluates candidate interest based on simulated responses
- **Ranked Shortlist**: Final ranking combining Match (65%) + Interest (35%) scores
- **Recommendation Labels**: Strong Recommend, Recommend, Consider, Low Priority

## 🏗️ Architecture

```
talent_scouting_agent/
├── app.py                    # Streamlit UI
├── requirements.txt          # Dependencies
├── .env.example             # Environment template
├── data/
│   ├── candidates.json      # 38 synthetic candidate profiles
│   ├── sample_jobs.json     # 3 sample job descriptions
│   └── sample_outputs.json  # Sample results
├── src/
│   ├── agent.py             # Main orchestration
│   ├── config.py            # Configuration
│   ├── models.py            # Pydantic data models
│   ├── jd_parser.py         # JD parsing
│   ├── candidate_matcher.py # Match scoring
│   ├── engagement_simulator.py # Conversation simulation
│   ├── scoring.py           # Score combination
│   ├── ranker.py            # Candidate ranking
│   ├── llm_client.py        # LLM with fallback
│   ├── data_loader.py       # Data loading
│   └── utils.py             # Utilities
└── tests/
    └── test_smoke.py        # Smoke tests
```

## � UI Preview

![Talent Scouting Agent UI](ui-screenshot.png)

The Streamlit UI provides an intuitive interface for recruiters to:
- Input job descriptions or select from sample jobs
- View parsed requirements and key metrics
- Browse ranked candidates with match/interest scores
- Explore detailed score breakdowns and simulated conversations

## �🚀 Quick Start

```bash
# Create virtual environment
py -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py
```

## 📋 Requirements

- Python 3.8+
- streamlit >= 1.28.0
- pydantic >= 2.0.0
- python-dotenv >= 1.0.0
- openai >= 1.0.0 (optional)

## ⚙️ Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
# OpenAI API key (optional - system works without it)
OPENAI_API_KEY=sk-your-key-here

# Optional: Model configuration
OPENAI_MODEL=gpt-4
LLM_TEMPERATURE=0.7
```

**Note**: The system works without an OpenAI API key using deterministic fallback logic.

## 📖 User Flow

1. **Input JD**: Paste a job description into the UI
2. **Parse**: System extracts structured requirements
3. **Match**: Calculates match scores for all candidates
4. **Engage**: Simulates 2-4 turn conversations
5. **Score**: Calculates interest scores from simulated responses
6. **Rank**: Combines scores (65% match + 35% interest)
7. **Output**: Displays ranked shortlist with recommendations

## 📊 Scoring Methodology

### Match Score (65% weight)
| Component | Weight |
|-----------|--------|
| Required Skills | 40% |
| Nice-to-Have Skills | 15% |
| Years of Experience | 20% |
| Seniority Alignment | 10% |
| Location/Work Mode | 8% |
| Education | 7% |

### Interest Score (35% weight)
| Component | Weight |
|-----------|--------|
| Response Positivity | 15% |
| Role Relevance | 15% |
| Location Fit | 15% |
| Salary Alignment | 10% |
| Availability | 20% |
| Engagement Quality | 15% |
| Openness to Move | 10% |

### Recommendation Labels
- **Strong Recommend**: Final score >= 80
- **Recommend**: Final score >= 65
- **Consider**: Final score >= 50
- **Low Priority**: Final score < 50

## 💡 Key Design Decisions

1. **Deterministic Scoring**: All scores are reproducible for demo reliability
2. **LLM Fallback**: Works without API key using rule-based logic
3. **Controlled Dataset**: 38 synthetic candidate profiles covering various roles, seniority levels, locations, and availability
4. **Modular Architecture**: Easy to swap components (e.g., different matching algorithms)
5. **Demo-Optimized**: Every output looks actionable to a recruiter

## 🔧 Trade-offs & Limitations

- **Simulated Conversations**: Candidate responses are simulated, not real
- **Limited Dataset**: 38 profiles may not cover all edge cases
- **No Real Outreach**: System simulates engagement, doesn't actually contact candidates
- **Basic JD Parser**: Rule-based parser may miss nuanced requirements
- **Fixed Weights**: Scoring weights are not adjustable via UI

## 🔮 Future Improvements

- [ ] Add real LLM-powered conversation generation
- [ ] Implement more sophisticated JD parsing
- [ ] Add candidate database CRUD operations
- [ ] Include more sample jobs and candidates
- [ ] Add export to CSV/JSON functionality
- [ ] Implement adjustable scoring weights
- [ ] Add email integration for real outreach

## 📄 License

MIT License

## 👤 Author

Built by Gangula Sri Harsha as a solo hackathon prototype for AI-powered recruiting.