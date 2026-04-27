# Architecture Document

## High-Level System Flow

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────────┐
│  Job Description │────▶│   JD Parser      │────▶│  Job Requirements   │
│     (Input)      │     │  (LLM + Fallback)│     │    (Structured)     │
└─────────────────┘     └──────────────────┘     └─────────────────────┘
                                                              │
                                                              ▼
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────────┐
│  Ranked         │◀────│   Scorer         │◀────│  Engagement          │
│  Shortlist       │     │  (65% Match +    │     │  Simulator           │
│     (Output)     │     │   35% Interest)  │     │  (2-4 turns)         │
└─────────────────┘     └──────────────────┘     └─────────────────────┘
         ▲                      ▲                        ▲
         │                      │                        │
         │                      │                        │
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────────┐
│  UI             │     │  Candidate       │     │  Candidate          │
│  (Streamlit)    │     │  Matcher         │     │  Dataset            │
│                 │     │  (Weighted)      │     │  (38 profiles)      │
└─────────────────┘     └──────────────────┘     └─────────────────────┘
```

## Module Responsibilities

### `app.py` - Streamlit UI
- Tab-based interface with 6 sections
- Handles user input and displays results
- Manages session state

### `agent.py` - Main Orchestration
- Coordinates the entire workflow
- Factory function for agent creation
- Returns `ShortlistOutput` containing all results

### `jd_parser.py` - JD Parsing
- Extracts structured requirements from raw JD text
- Uses LLM with deterministic fallback
- Returns `JobRequirement` model

### `candidate_matcher.py` - Match Scoring
- Calculates weighted match scores (0-100)
- Components: skills, experience, seniority, location, education
- Returns `MatchScoreBreakdown` with explanations

### `engagement_simulator.py` - Conversation Simulation
- Generates personalized outreach messages
- Simulates 2-4 turn conversations
- Returns `EngagementResult` with transcript and scores

### `scoring.py` - Score Combination
- Combines match (65%) and interest (35%) scores
- Generates recommendation labels
- Provides score formatting utilities

### `ranker.py` - Candidate Ranking
- Orchestrates matching and engagement
- Sorts and filters candidates
- Generates summary statistics

### `llm_client.py` - LLM Integration
- Optional OpenAI API integration
- Deterministic fallback when API unavailable
- Methods for JD parsing, outreach, response simulation

### `data_loader.py` - Data Loading
- Loads candidate profiles from JSON
- Loads sample jobs
- Provides candidate lookup utilities

### `models.py` - Data Models
- Pydantic models for all data structures
- `Candidate`, `JobRequirement`, `ScoredCandidate`, etc.
- Type safety and validation

### `config.py` - Configuration
- Central configuration management
- Scoring weights
- Thresholds and limits

## Scoring Methodology

### Match Score Calculation

```
Match Score = (Required Skills × 0.40) +
              (Nice-to-Have × 0.15) +
              (Experience × 0.20) +
              (Seniority × 0.10) +
              (Location × 0.08) +
              (Education × 0.07)
```

Each component is scored 0-100:
- **Required Skills**: % of required skills present in candidate profile
- **Nice-to-Have Skills**: % of nice-to-have skills present
- **Experience**: Based on years vs. required (100 if aligned, decreases for over/under)
- **Seniority**: Title alignment with job seniority level
- **Location/Work Mode**: Compatibility score
- **Education**: Level match (PhD >= Master's >= Bachelor's >= Associate)

### Interest Score Calculation

```
Interest Score = (Response Positivity × 0.15) +
                 (Role Relevance × 0.15) +
                 (Location Fit × 0.15) +
                 (Salary Alignment × 0.10) +
                 (Availability × 0.20) +
                 (Engagement Quality × 0.15) +
                 (Openness to Move × 0.10)
```

Components derived from:
- **Response Positivity**: Keyword analysis of simulated responses
- **Role Relevance**: Alignment with candidate career interests
- **Location Fit**: Work mode and location compatibility
- **Salary Alignment**: Expected vs. offered salary range
- **Availability**: Notice period (immediately = 100, not-looking = 25)
- **Engagement Quality**: Response length and depth
- **Openness to Move**: Final response analysis

### Final Score

```
Final Score = (Match Score × 0.65) + (Interest Score × 0.35)
```

### Recommendation Labels

| Label | Score Range |
|-------|-------------|
| Strong Recommend | >= 80 |
| Recommend | 65-79 |
| Consider | 50-64 |
| Low Priority | < 50 |

## Reasons for chosing this Design

### 1. Speed of Implementation
- Modular design allows parallel development
- Reusable components across modules
- Clear interfaces between components

### 2. Demo Reliability
- Deterministic scoring ensures reproducible results
- Controlled dataset prevents unexpected edge cases
- Fallback logic works without external APIs

### 3. Practical Output
- Recruiter-friendly shortlist format
- Explainable scores with breakdowns
- Actionable next steps

### 4. Extensibility
- Easy to add new scoring components
- Swappable LLM client
- Configurable weights

## Where Deterministic Logic is Used

1. **JD Parsing (fallback)**: Rule-based skill extraction, seniority detection
2. **Match Scoring**: Weighted component scoring, no randomness
3. **Engagement Simulation (fallback)**: Template-based responses, deterministic selection
4. **Interest Scoring**: Keyword-based positivity analysis
5. **Ranking**: Sort by final score, deterministic order

## Where LLM Assistance is Used

1. **JD Parsing (primary)**: Natural language understanding for requirement extraction
2. **Outreach Generation**: Personalized recruiter messages
3. **Response Simulation**: Natural candidate responses (when API available)

## Failure Handling / Fallbacks

| Component | Primary | Fallback |
|-----------|---------|----------|
| JD Parsing | OpenAI API | Rule-based extraction |
| Outreach | OpenAI API | Template-based |
| Response Sim | OpenAI API | Deterministic templates |
| Data Loading | JSON files | Empty list with error |

### No API Key Behavior
When `OPENAI_API_KEY` is not set or is invalid:
- System continues with deterministic fallbacks
- All scoring remains fully functional
- User sees a note about LLM features being disabled

## Data Flow

```
User Input (JD)
    │
    ▼
┌─────────────┐
│ JD Parser   │ ──▶ JobRequirement
└─────────────┘
    │
    ▼
┌─────────────┐     ┌─────────────┐
│ Data Loader │ ──▶ │ Candidate[] │
└─────────────┘     └─────────────┘
    │                      │
    ▼                      ▼
┌─────────────┐     ┌─────────────┐
│   Ranker    │     │   Matcher   │
└─────────────┘     └─────────────┘
    │                      │
    │                      ▼
    │              ┌─────────────┐
    │              │   Match     │
    │              │   Score     │
    │              └─────────────┘
    │                      │
    ▼                      ▼
┌─────────────┐     ┌─────────────┐
│  Engagement │     │   Scored   │
│  Simulator  │     │  Candidate │
└─────────────┘     └─────────────┘
    │                      │
    ▼                      ▼
┌─────────────┐     ┌─────────────┐
│  Interest   │     │   Final     │
│  Score      │     │   Score     │
└─────────────┘     └─────────────┘
    │
    ▼
┌─────────────┐
│  Shortlist  │
│  Output     │
└─────────────┘
```

## Configuration

All configurable parameters in `config.py`:
- Scoring weights (MATCH_SCORE_WEIGHT, INTEREST_SCORE_WEIGHT)
- Component weights (REQUIRED_SKILLS_WEIGHT, etc.)
- Thresholds (STRONG_RECOMMEND_THRESHOLD, etc.)
- Limits (MAX_CONVERSATION_TURNS, etc.)
- Paths (DATA_DIR, CANDIDATES_FILE, etc.)