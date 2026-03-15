import os
from typing import Dict
from openai import OpenAI
from feedback.prompts import FEEDBACK_PROMPT, SUMMARY_PROMPT


class FeedbackAnalyzer:
    """
    Uses GPT-4 to generate prioritized, specific resume improvement feedback
    grounded in the extracted profile and job requirements.
    """

    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def analyze(self, extracted: Dict, job_description: str, match_result: Dict) -> Dict:
        skills_list = ", ".join([s["name"] for s in extracted.get("skills", [])])
        roles_list = ", ".join([f"{r['title']} at {r['company']}" for r in extracted.get("roles", [])])
        gaps_list = ", ".join(match_result.get("keyword_gaps", []))
        overall_score = match_result.get("overall_score", 0)

        feedback_prompt = FEEDBACK_PROMPT.format(
            skills=skills_list,
            roles=roles_list,
            qualifications=", ".join(extracted.get("qualifications", [])),
            keyword_gaps=gaps_list,
            overall_score=overall_score,
            job_description=job_description[:2000]
        )

        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": feedback_prompt}],
            temperature=0.3
        )
        raw = response.choices[0].message.content

        improvements = self._parse_improvements(raw)

        summary_prompt = SUMMARY_PROMPT.format(
            skills=skills_list,
            gaps=gaps_list,
            score=overall_score,
            job_description=job_description[:1000]
        )
        summary_response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": summary_prompt}],
            temperature=0.3,
            max_tokens=200
        )
        summary = summary_response.choices[0].message.content.strip()

        return {
            "improvements": improvements,
            "summary": summary,
            "raw_feedback": raw
        }

    def _parse_improvements(self, raw: str):
        """Parse GPT output into structured improvement items."""
        improvements = []
        lines = raw.strip().split("\n")
        current = {}

        for line in lines:
            line = line.strip()
            if not line:
                if current:
                    improvements.append(current)
                    current = {}
                continue
            if line.startswith("TITLE:"):
                current["title"] = line.replace("TITLE:", "").strip()
            elif line.startswith("PRIORITY:"):
                current["priority"] = line.replace("PRIORITY:", "").strip()
            elif line.startswith("DETAIL:"):
                current["detail"] = line.replace("DETAIL:", "").strip()

        if current:
            improvements.append(current)

        # Fallback if parsing fails
        if not improvements:
            improvements = [{"title": "Review full feedback", "priority": "Medium", "detail": raw}]

        return improvements[:5]
