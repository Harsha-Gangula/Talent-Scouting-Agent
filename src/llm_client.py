"""LLM client with deterministic fallback."""
import os
from typing import Optional, List, Dict, Any

from src.config import OPENAI_API_KEY, OPENAI_MODEL, LLM_TEMPERATURE


class LLMClient:
    """Client for LLM API calls with fallback to deterministic logic."""

    def __init__(self):
        self.api_key = OPENAI_API_KEY
        self.model = OPENAI_MODEL
        self.temperature = LLM_TEMPERATURE
        self._client = None
        self._is_available = None

    @property
    def is_available(self) -> bool:
        """Check if LLM API is available."""
        if self._is_available is not None:
            return self._is_available

        if not self.api_key or self.api_key == "sk-your-key-here":
            self._is_available = False
            return False

        try:
            from openai import OpenAI
            self._client = OpenAI(api_key=self.api_key)
            # Test with a simple call
            self._client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "test"}],
                max_tokens=5,
            )
            self._is_available = True
        except Exception:
            self._is_available = False

        return self._is_available

    def parse_jd(self, jd_text: str) -> Dict[str, Any]:
        """Parse job description using LLM or fallback."""
        if self.is_available:
            return self._parse_jd_with_llm(jd_text)
        return self._parse_jd_deterministic(jd_text)

    def _parse_jd_with_llm(self, jd_text: str) -> Dict[str, Any]:
        """Parse JD using LLM."""
        prompt = f"""Parse this job description and extract structured requirements.
Return a JSON object with these fields:
- role_title: The job title
- seniority: junior, mid, senior, lead, or principal
- required_skills: list of must-have skills
- nice_to_have_skills: list of preferred skills
- min_years_experience: minimum years required
- preferred_education: preferred education level
- location: job location
- work_mode: remote, hybrid, or onsite
- domain: industry or domain
- responsibilities: list of key responsibilities
- salary_range: if mentioned

Job Description:
{jd_text}

Return ONLY valid JSON, no explanation."""

        try:
            response = self._client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=self.temperature,
                max_tokens=1000,
            )
            import json
            return json.loads(response.choices[0].message.content)
        except Exception as e:
            print(f"LLM parsing failed: {e}, using fallback")
            return self._parse_jd_deterministic(jd_text)

    def _parse_jd_deterministic(self, jd_text: str) -> Dict[str, Any]:
        """Parse JD using rule-based logic."""
        text_lower = jd_text.lower()

        # Extract role title (first line or prominent title)
        lines = jd_text.split("\n")
        role_title = lines[0].strip() if lines else "Software Engineer"

        # Determine seniority
        seniority = "mid"
        if any(w in text_lower for w in ["principal", "staff", "architect", "director"]):
            seniority = "principal"
        elif any(w in text_lower for w in ["lead", "manager", "head"]):
            seniority = "lead"
        elif any(w in text_lower for w in ["senior", "sr.", "sr "]):
            seniority = "senior"
        elif any(w in text_lower for w in ["junior", "jr.", "jr "]):
            seniority = "junior"

        # Extract skills
        tech_skills = [
            "python", "java", "javascript", "typescript", "react", "angular", "vue",
            "node.js", "nodejs", "sql", "postgresql", "mysql", "mongodb", "docker",
            "kubernetes", "aws", "azure", "gcp", "git", "rest", "api", "graphql",
            "machine learning", "ml", "deep learning", "tensorflow", "pytorch",
            "data science", "analytics", "tableau", "power bi", "excel", "scala",
            "spark", "hadoop", "kafka", "flink", "golang", "rust", "c++", "c#",
        ]

        required_skills = []
        nice_to_have_skills = []

        for skill in tech_skills:
            if skill in text_lower:
                if any(w in text_lower for w in ["require", "must have", "essential"]):
                    required_skills.append(skill)
                else:
                    if skill not in required_skills:
                        nice_to_have_skills.append(skill)

        # Default required skills if none found
        if not required_skills:
            required_skills = ["python", "javascript"]

        # Extract years of experience
        import re
        exp_matches = re.findall(r"(\d+)\+?\s*(?:years?|yrs?)\s*(?:of)?\s*(?:experience|exp)?", text_lower)
        min_years = 3
        if exp_matches:
            min_years = int(exp_matches[0])

        # Extract location
        location = "Remote"
        location_patterns = ["san francisco", "new york", "seattle", "austin", "boston", "chicago", "los angeles"]
        for loc in location_patterns:
            if loc in text_lower:
                location = loc.title()
                break

        # Determine work mode
        work_mode = "hybrid"
        if "remote" in text_lower:
            work_mode = "remote"
        elif "onsite" in text_lower or "on-site" in text_lower or "in office" in text_lower:
            work_mode = "onsite"

        # Extract domain
        domain = "Technology"
        if "data" in text_lower or "analytics" in text_lower:
            domain = "Data Science"
        elif "ml" in text_lower or "machine learning" in text_lower:
            domain = "ML/AI"
        elif "frontend" in text_lower or "front-end" in text_lower:
            domain = "Frontend"
        elif "backend" in text_lower or "back-end" in text_lower:
            domain = "Backend"

        # Extract responsibilities
        responsibilities = []
        if "responsibilities" in text_lower:
            resp_start = text_lower.find("responsibilities")
            resp_text = jd_text[resp_start:resp_start+500]
            for line in resp_text.split("\n"):
                if line.strip() and len(line.strip()) > 20:
                    responsibilities.append(line.strip())

        return {
            "role_title": role_title,
            "seniority": seniority,
            "required_skills": required_skills[:5],
            "nice_to_have_skills": nice_to_have_skills[:5],
            "min_years_experience": min_years,
            "preferred_education": "Bachelor's",
            "location": location,
            "work_mode": work_mode,
            "domain": domain,
            "responsibilities": responsibilities[:5],
            "salary_range": None,
        }

    def generate_outreach(self, candidate: dict, job: dict) -> str:
        """Generate personalized outreach message."""
        if self.is_available:
            return self._generate_outreach_with_llm(candidate, job)
        return self._generate_outreach_deterministic(candidate, job)

    def _generate_outreach_with_llm(self, candidate: dict, job: dict) -> str:
        """Generate outreach using LLM."""
        prompt = f"""Generate a personalized recruiter outreach message for this candidate.

Candidate Profile:
- Name: {candidate.get('name', 'Candidate')}
- Title: {candidate.get('title', 'Engineer')}
- Current Company: {candidate.get('current_company', 'Company')}
- Skills: {', '.join(candidate.get('skills', []))}
- Summary: {candidate.get('summary', '')}

Job:
- Role: {job.get('role_title', 'Position')}
- Company: (not specified)
- Key Skills: {', '.join(job.get('required_skills', []))}

Write a brief, professional outreach message (2-3 sentences) that:
1. Introduces the opportunity
2. Mentions something specific about the candidate's background
3. Asks if they're interested

Keep it concise and natural."""

        try:
            response = self._client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=self.temperature,
                max_tokens=200,
            )
            return response.choices[0].message.content
        except Exception:
            return self._generate_outreach_deterministic(candidate, job)

    def _generate_outreach_deterministic(self, candidate: dict, job: dict) -> str:
        """Generate outreach using templates."""
        name = candidate.get("name", "there")
        role = job.get("role_title", "Software Engineer")
        skills = candidate.get("skills", [])[:3]
        company = candidate.get("current_company", "your current company")

        skill_mention = f"your experience with {', '.join(skills)}" if skills else "your technical background"

        templates = [
            f"Hi {name}, I came across your profile and think you'd be a great fit for a {role} position we're working on. Your {skill_mention} at {company} caught my attention - would you be open to a brief conversation about this opportunity?",
            f"Hello {name}, I'm reaching out about an exciting {role} role that aligns well with your background. Given {skill_mention}, I believe this could be a strong match. Are you interested in learning more?",
            f"Hi {name}, I noticed your profile and wanted to reach out about a {role} opportunity. Your experience with {', '.join(skills) if skills else 'relevant technologies'} looks very relevant. Would you be open to a quick chat?",
        ]

        # Use candidate ID to deterministically select template
        candidate_id = candidate.get("id", "0")
        idx = sum(ord(c) for c in candidate_id) % len(templates)
        return templates[idx]

    def simulate_response(self, candidate: dict, recruiter_message: str, job: dict, turn: int) -> str:
        """Simulate candidate response."""
        if self.is_available:
            return self._simulate_response_with_llm(candidate, recruiter_message, job, turn)
        return self._simulate_response_deterministic(candidate, recruiter_message, job, turn)

    def _simulate_response_with_llm(self, candidate: dict, recruiter_message: str, job: dict, turn: int) -> str:
        """Simulate response using LLM."""
        prompt = f"""Simulate a candidate response in a recruitment conversation.

Candidate Profile:
- Name: {candidate.get('name', 'Candidate')}
- Title: {candidate.get('title', 'Engineer')}
- Location: {candidate.get('location', 'Unknown')}
- Work Preference: {candidate.get('work_preference', 'Unknown')}
- Salary Expectation: {candidate.get('salary_expectation', 'Not specified')}
- Career Interests: {', '.join(candidate.get('career_interests', []))}
- Availability: {candidate.get('availability', 'Unknown')}

Job:
- Role: {job.get('role_title', 'Position')}
- Location: {job.get('location', 'Remote')}
- Work Mode: {job.get('work_mode', 'hybrid')}
- Salary Range: {job.get('salary_range', 'Not specified')}

Recruiter Message: {recruiter_message}

This is turn {turn} of the conversation. Generate a realistic candidate response that:
1. Is consistent with the candidate's profile and preferences
2. Advances or closes the conversation naturally
3. Feels authentic and human

Keep response to 1-2 sentences."""

        try:
            response = self._client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=self.temperature,
                max_tokens=150,
            )
            return response.choices[0].message.content
        except Exception:
            return self._simulate_response_deterministic(candidate, recruiter_message, job, turn)

    def _simulate_response_deterministic(self, candidate: dict, recruiter_message: str, job: dict, turn: int) -> str:
        """Simulate response using rule-based logic."""
        name = candidate.get("name", "there")
        work_pref = candidate.get("work_preference", "hybrid")
        job_work_mode = job.get("work_mode", "hybrid")
        availability = candidate.get("availability", "unknown")
        salary_exp = candidate.get("salary_expectation", "")
        location = candidate.get("location", "")
        job_location = job.get("location", "Remote")

        # Calculate openness score based on profile
        openness_score = 50

        # Adjust based on availability
        if availability in ["immediately", "2_weeks"]:
            openness_score += 20
        elif availability == "1_month":
            openness_score += 10
        elif availability == "not-looking":
            openness_score -= 30

        # Adjust based on work preference match
        if work_pref == job_work_mode or job_work_mode == "hybrid":
            openness_score += 10
        elif work_pref == "remote" and job_work_mode == "remote":
            openness_score += 10

        # Adjust based on location
        if location.lower() == job_location.lower() or "remote" in job_location.lower():
            openness_score += 10

        # Turn-based responses
        if turn == 1:
            # First response to outreach
            if openness_score >= 70:
                responses = [
                    f"Hi! Thanks for reaching out. I'm definitely interested in learning more about the {job.get('role_title', 'role')} opportunity. What would you like to know?",
                    f"Hello! Thank you for reaching out. Yes, I'm open to exploring new opportunities. Could you tell me more about the role and team?",
                    f"Hi there! I appreciate you reaching out. I'm currently happy in my role but always open to the right opportunity. Please share more details.",
                ]
            elif openness_score >= 40:
                responses = [
                    f"Hi {name}, thanks for reaching out. I'm curious about the opportunity - could you share more details about the role and compensation range?",
                    f"Hello! Thanks for connecting. I'm open to hearing more, but I'd need to understand the full picture - team, tech stack, and growth opportunities. What can you share?",
                    f"Hi! I appreciate you reaching out. I'm interested but have some questions about the role - can you tell me more about the day-to-day?",
                ]
            else:
                responses = [
                    f"Hi, thanks for reaching out. I'm not actively looking but could be open to the right opportunity. What specifically are you looking for?",
                    f"Hello! I'm currently focused on my current role. Could you share more about what makes this a good fit?",
                    f"Hi, thanks for connecting. I'm selective about opportunities - could you tell me more about the role and why you thought I'd be a fit?",
                ]
            idx = sum(ord(c) for c in candidate.get("id", "0")) % len(responses)
            return responses[idx]

        elif turn == 2:
            # Second turn - probing
            if openness_score >= 60:
                responses = [
                    f"The role sounds interesting. I'm particularly drawn to the {job.get('domain', 'technology')} focus. What's the team size and tech stack?",
                    f"That sounds promising. I'd love to learn more about the growth opportunities and the team's culture. What's the hiring manager's style?",
                    f"I'm definitely interested. Can you tell me about the interview process and what the first 90 days would look like?",
                ]
            else:
                responses = [
                    f"Thanks for the additional info. I'm still evaluating - can you tell me more about the compensation and benefits?",
                    f"Interesting. What are the main challenges the team is facing that this role would help solve?",
                    f"I appreciate the details. What's the timeline for the hiring process?",
                ]
            idx = (sum(ord(c) for c in candidate.get("id", "0")) + 1) % len(responses)
            return responses[idx]

        else:
            # Third+ turn - decision or wrap up
            if openness_score >= 50:
                responses = [
                    f"This sounds like a great opportunity. I'm ready to move forward - what's the next step?",
                    f"I'm interested. Could we schedule a call with the hiring manager?",
                    f"I'd like to proceed. What's the best way to move forward?",
                ]
            else:
                responses = [
                    f"Thanks for your time. I need to think about this more. Can we reconnect in a week?",
                    f"I appreciate the opportunity but this isn't the right time for me. Let's stay in touch.",
                    f"Thank you for the detailed information. I'm not sure this is the right fit, but I appreciate your time.",
                ]
            idx = (sum(ord(c) for c in candidate.get("id", "0")) + turn) % len(responses)
            return responses[idx]


# Global client instance
llm_client = LLMClient()