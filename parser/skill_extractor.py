import json
import re
from pathlib import Path
from typing import Dict, List


class SkillExtractor:
    """
    Extracts skills, roles, dates, and qualifications from resume text.
    Uses spaCy NER combined with a curated skill ontology.
    """

    def __init__(self):
        self._nlp = None
        self.skill_ontology = self._load_ontology()

    @property
    def nlp(self):
        if self._nlp is None:
            import spacy
            try:
                self._nlp = spacy.load("en_core_web_md")
            except OSError:
                raise OSError(
                    "spaCy model not found. Run: python -m spacy download en_core_web_md"
                )
        return self._nlp

    def _load_ontology(self) -> Dict:
        ontology_path = Path(__file__).parent.parent / "data" / "skill_ontology.json"
        if ontology_path.exists():
            with open(ontology_path) as f:
                return json.load(f)
        return {}

    def extract(self, text: str) -> Dict:
        doc = self.nlp(text)
        text_lower = text.lower()

        skills = self._extract_skills(text_lower)
        roles = self._extract_roles(doc)
        qualifications = self._extract_qualifications(doc, text)
        total_years = self._estimate_experience(text)

        return {
            "skills": skills,
            "roles": roles,
            "qualifications": qualifications,
            "total_years": total_years,
            "raw_text": text
        }

    def _extract_skills(self, text_lower: str) -> List[Dict]:
        found = []
        all_skills = self.skill_ontology.get("technical_skills", [])

        for skill in all_skills:
            name = skill["name"].lower()
            mentions = len(re.findall(r'\b' + re.escape(name) + r'\b', text_lower))
            if mentions > 0:
                confidence = min(95, 50 + (mentions * 15))
                found.append({
                    "name": skill["name"],
                    "category": skill.get("category", "Technical"),
                    "mentions": mentions,
                    "confidence": confidence
                })

        return sorted(found, key=lambda x: x["mentions"], reverse=True)

    def _extract_roles(self, doc) -> List[Dict]:
        roles = []
        # Use spaCy ORG and PERSON entities + date spans to infer roles
        orgs = [ent.text for ent in doc.ents if ent.label_ == "ORG"]
        dates = [ent.text for ent in doc.ents if ent.label_ == "DATE"]

        # Simple heuristic: find job title patterns near org names
        title_patterns = [
            r'(engineer|developer|scientist|analyst|manager|lead|architect|director)',
            r'(senior|junior|staff|principal|mid-level)',
        ]
        titles = []
        for pattern in title_patterns:
            matches = re.findall(pattern, doc.text.lower())
            titles.extend(matches)

        for i, org in enumerate(orgs[:3]):  # cap at 3 roles
            roles.append({
                "company": org,
                "title": titles[i] if i < len(titles) else "Role detected",
                "date": dates[i] if i < len(dates) else "Date not parsed"
            })
        return roles

    def _extract_qualifications(self, doc, text: str) -> List[str]:
        quals = []
        degree_patterns = [
            r'\b(B\.?S\.?|M\.?S\.?|Ph\.?D\.?|Bachelor|Master|Associate)\b[^,\n]*',
            r'\b(AWS|GCP|Azure|PMP|CPA|CFA)\b[^,\n]*(?:Certified|Certification)?',
        ]
        for pattern in degree_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            quals.extend([m.strip() for m in matches if len(m.strip()) > 3])
        return list(set(quals))[:6]

    def _estimate_experience(self, text: str) -> str:
        year_ranges = re.findall(r'(20\d{2})\s*[-–]\s*(20\d{2}|present|current)', text, re.IGNORECASE)
        if not year_ranges:
            return "N/A"
        total = 0
        import datetime
        current_year = datetime.datetime.now().year
        for start, end in year_ranges:
            end_year = current_year if end.lower() in ("present", "current") else int(end)
            total += max(0, end_year - int(start))
        return f"{total}+"
