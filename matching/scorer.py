from typing import Dict


SECTION_WEIGHTS = {
    "Work Experience": ["experience", "engineer", "developer", "deployed", "built", "led", "managed"],
    "Skills Section": ["python", "langchain", "aws", "docker", "kubernetes", "sql", "api"],
    "Summary / Objective": ["summary", "objective", "seeking", "experienced", "passionate"],
    "Education": ["university", "degree", "bachelor", "master", "gpa", "graduated"],
    "Projects": ["project", "built", "github", "deployed", "production", "open source"],
}


class ResumeScorer:
    """
    Scores individual resume sections against job requirements.
    Simple keyword density + presence scoring — fast and transparent.
    """

    def score(self, extracted: Dict, job_description: str) -> Dict[str, int]:
        raw_text = extracted.get("raw_text", "").lower()
        jd_lower = job_description.lower()
        scores = {}

        for section, keywords in SECTION_WEIGHTS.items():
            section_score = 0
            for kw in keywords:
                if kw in raw_text:
                    section_score += 10
                if kw in jd_lower and kw in raw_text:
                    section_score += 5  # bonus for JD alignment

            # Normalize to 0-100
            max_possible = len(keywords) * 15
            scores[section] = min(100, round((section_score / max_possible) * 100))

        return scores
