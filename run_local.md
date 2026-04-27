# Run Instructions

## Prerequisites

- Python 3.8 or higher
- Windows, macOS, or Linux

## Quick Start

### 1. Clone or Navigate to Project

```bash
cd talent_scouting_agent
```

### 2. Create Virtual Environment

**Windows (PowerShell):**
```powershell
py -m venv venv
```

**Windows (CMD):**
```cmd
python -m venv venv
```

**macOS/Linux:**
```bash
python3 -m venv venv
```

### 3. Activate Virtual Environment

**Windows (PowerShell):**
```powershell
venv\Scripts\Activate
```

**Windows (CMD):**
```cmd
venv\Scripts\activate.bat
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. (Optional) Configure Environment

Copy the example environment file:

```bash
copy .env.example .env
```

Edit `.env` if you want to use OpenAI API (optional):

```bash
# .env file
OPENAI_API_KEY=sk-your-openai-key-here
```

**Note**: The system works without an OpenAI API key using deterministic fallback logic.

### 6. Run the Application

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

## Usage Guide

### Step 1: Input Job Description

1. Open the app in your browser
2. In the first tab "Job Description Input":
   - Optionally check "Use a sample job description" to load a pre-defined JD
   - Or paste your own job description in the text area
3. Click "🔍 Analyze Job & Find Candidates"
4. Adjust "Max candidates" slider if needed (default: 15)

### Step 2: Review Results

Navigate through the tabs:

1. **Parsed Requirements**: See extracted job requirements
2. **Candidate Matching**: View match score breakdowns
3. **Engagement Simulation**: See conversation transcripts
4. **Final Shortlist**: View ranked candidates with recommendations

### Step 3: Take Action

- Use the "Final Shortlist" tab to identify top candidates
- Review conversation transcripts for personalization
- Check availability and contact candidates

## Troubleshooting

### "ModuleNotFoundError: No module named 'streamlit'"

```bash
pip install streamlit
```

### "FileNotFoundError: [Errno 2] No such file or directory: 'data\\candidates.json'"

Ensure you're running from the project root directory:
```bash
cd talent_scouting_agent
streamlit run app.py
```

### "OpenAI API Error" or Rate Limit

The system will automatically use deterministic fallback. No action needed - everything will work without API key.

### Port Already in Use

Specify a different port:
```bash
streamlit run app.py --server.port 8502
```

## Project Structure

```
talent_scouting_agent/
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── .env.example           # Environment template
├── README.md              # Project overview
├── ARCHITECTURE.md        # Technical architecture
├── run_local.md           # This file
├── data/
│   ├── candidates.json    # 38 candidate profiles
│   ├── sample_jobs.json   # 3 sample JDs
│   └── sample_outputs.json
├── src/
│   ├── __init__.py
│   ├── config.py          # Configuration
│   ├── models.py          # Data models
│   ├── agent.py           # Main agent
│   ├── jd_parser.py       # JD parsing
│   ├── candidate_matcher.py # Match scoring
│   ├── engagement_simulator.py # Conversation
│   ├── scoring.py         # Score combination
│   ├── ranker.py          # Ranking
│   ├── llm_client.py      # LLM integration
│   ├── data_loader.py     # Data loading
│   └── utils.py           # Utilities
└── tests/
    └── test_smoke.py      # Smoke tests
```

## Testing

Run smoke tests:

```bash
python -m pytest tests/test_smoke.py -v
```

Or run directly:

```bash
python tests/test_smoke.py
```

## Expected Output

When running successfully, you should see:

1. **Tab 1 (JD Input)**: Text area for job description
2. **Tab 2 (Parsed Requirements)**: Extracted skills, experience, etc.
3. **Tab 3 (Candidate Matching)**: List of candidates with scores
4. **Tab 4 (Engagement)**: Conversation transcripts
5. **Tab 5 (Shortlist)**: Ranked candidates with recommendations
6. **Tab 6 (Architecture)**: System documentation

## Demo Tips

1. **Use Sample Jobs**: Start with sample job descriptions for consistent results
2. **Check All Tabs**: Each tab provides different insights
3. **Expand Candidates**: Click on candidates to see detailed breakdowns
4. **Review Conversations**: Read the simulated conversations for personalization ideas
5. **Focus on Top Candidates**: Strong Recommend candidates are priority contacts

## Performance

- Initial load: ~2-3 seconds
- JD parsing: ~1 second
- Candidate matching (38 candidates): ~2 seconds
- Engagement simulation (15 candidates): ~5 seconds
- Total workflow: ~10 seconds

## Next Steps

After running successfully, consider:

1. Adding more candidate profiles to `data/candidates.json`
2. Creating additional sample jobs in `data/sample_jobs.json`
3. Adding your own job descriptions
4. Exploring the code in `src/` to understand the architecture
5. Adding OpenAI API key for enhanced LLM features