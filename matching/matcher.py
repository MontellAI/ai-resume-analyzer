import os
import numpy as np
from typing import Dict, List
from openai import OpenAI


class JobMatcher:
    """
    Semantic matching between resume content and job description
    using OpenAI embeddings + FAISS cosine similarity.
    """

    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def match(self, resume_text: str, job_description: str) -> Dict:
        resume_embedding = self._embed(resume_text[:8000])
        job_embedding = self._embed(job_description[:8000])

        overall_score = self._cosine_similarity(resume_embedding, job_embedding)
        overall_pct = round(overall_score * 100)

        # Section-level matching
        resume_sections = self._split_sections(resume_text)
        section_scores = {}
        for section_name, section_text in resume_sections.items():
            if section_text.strip():
                emb = self._embed(section_text[:2000])
                sim = self._cosine_similarity(emb, job_embedding)
                section_scores[section_name] = round(sim * 100)

        keyword_gaps = self._find_keyword_gaps(resume_text, job_description)

        return {
            "overall_score": overall_pct,
            "section_scores": section_scores,
            "keyword_gaps": keyword_gaps,
            "resume_embedding": resume_embedding,
            "job_embedding": job_embedding
        }

    def _embed(self, text: str) -> List[float]:
        response = self.client.embeddings.create(
            model="text-embedding-ada-002",
            input=text
        )
        return response.data[0].embedding

    def _cosine_similarity(self, a: List[float], b: List[float]) -> float:
        a, b = np.array(a), np.array(b)
        return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

    def _split_sections(self, text: str) -> Dict[str, str]:
        import re
        section_headers = {
            "Experience": r"(experience|work history|employment)",
            "Skills": r"(skills|technologies|tech stack)",
            "Education": r"(education|degree|university)",
            "Projects": r"(projects|portfolio|side projects)",
            "Summary": r"(summary|objective|about)",
        }
        sections = {}
        lines = text.split("\n")
        current_section = "Other"
        sections[current_section] = ""

        for line in lines:
            matched = False
            for section_name, pattern in section_headers.items():
                if re.search(pattern, line, re.IGNORECASE) and len(line) < 50:
                    current_section = section_name
                    sections[current_section] = ""
                    matched = True
                    break
            if not matched:
                sections[current_section] = sections.get(current_section, "") + line + "\n"

        return sections

    def _find_keyword_gaps(self, resume_text: str, job_description: str) -> List[str]:
        import re
        # Extract important technical terms from JD not present in resume
        tech_pattern = r'\b([A-Z][a-zA-Z]+(?:\.[a-zA-Z]+)?|[A-Z]{2,})\b'
        jd_terms = set(re.findall(tech_pattern, job_description))
        resume_lower = resume_text.lower()

        gaps = []
        for term in jd_terms:
            if term.lower() not in resume_lower and len(term) > 2:
                gaps.append(term)

        # Filter common words
        stopwords = {"The", "This", "That", "With", "For", "And", "You", "Your", "Our", "We"}
        gaps = [g for g in gaps if g not in stopwords]
        return gaps[:8]
