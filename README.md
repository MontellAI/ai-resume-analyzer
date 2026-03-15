# AI Resume Analyzer

**LLM + NLP resume intelligence — extract, compare, improve**

Most resume feedback is vague. "Add more action verbs" doesn't tell you you're missing the exact keywords ATS systems and hiring managers are scanning for. This tool does the actual analysis: parses your resume, extracts skills and experience using NLP, compares them against real job requirements semantically, and generates specific, ranked improvement suggestions grounded in what the target role actually needs.

---

## What It Does

Upload a PDF or DOCX resume and a target job description. The system:

1. **Extracts** skills, experience, qualifications, and keywords using spaCy NLP + entity recognition
2. **Embeds** both the resume and job description, runs semantic similarity matching via FAISS
3. **Compares** candidate profile against role requirements side by side
4. **Generates** prioritized improvement feedback using GPT-4 — specific gaps, missing keywords, weak sections
5. **Scores** each resume section (Work Experience, Skills, Summary, Education, Projects)

The output isn't generic. If your resume is missing "LangChain" and "RAG" for an AI Engineer role, it tells you that directly — not "consider adding relevant keywords."

---

## Architecture

![System Architecture](assets/Architecture.jpeg)

**Pipeline:** Resume Upload (PDF/DOCX) → Text Extraction → NLP Skill Detection → Vector Embedding → Semantic Job Matching → LLM Feedback Generation

---

## Resume Analysis Pipeline

![Resume Analysis Pipeline](assets/Resume_Analysis_Pipeline.jpeg)

Three-stage pipeline: **Extract → Analyze → Improve**

- **Extract**: PyMuPDF / python-docx pulls raw text; spaCy identifies skills, roles, dates, organizations
- **Analyze**: FAISS semantic search matches resume content against job requirement vectors
- **Improve**: GPT-4 reasons over the gap between extracted profile and role requirements

---

## Dashboard

![Resume Dashboard](assets/Resume_Dashboard.jpeg)

Streamlit frontend with sidebar navigation: Dashboard, Resume Upload, Resume Analysis, Skill Gap, Job Matching. The overview panel shows extracted skills and per-skill match percentages against the target role.

---

## Skill Extraction View

![Skill Extraction View](assets/Skill_Extraction_View.jpeg)

spaCy NER + custom skill ontology extracts:
- Technical skills with mention frequency and confidence
- Work experience with date parsing and duration calculation
- Qualifications (degrees, certifications, portfolio signals)
- Extraction summary: skills found, roles detected, keyword gaps

---

## Resume vs. Job Comparison

![Resume Comparison View](assets/Resume_Comparison_View.jpeg)

Side-by-side view of candidate profile against target role requirements. Match summary shows skills matched, partial matches, missing skills, and an overall match percentage. Tells you exactly what's there, what's close, and what's missing.

---

## LLM Feedback Output

![LLM Feedback Output](assets/LLM_Feedback_Output.jpeg)

GPT-4 analysis returns:
- Overall resume score with section breakdowns
- Prioritized improvement areas (High / Medium / Low)
- Specific keyword gaps flagged against the target role
- A written summary paragraph with the single most important fix

---

## Tech Stack

| Layer | Tools |
|---|---|
| LLM | GPT-4 via OpenAI API |
| NLP | spaCy (NER, skill extraction) |
| Vector Search | FAISS |
| Document Parsing | PyMuPDF (PDF), python-docx (DOCX) |
| Frontend | Streamlit |
| Language | Python 3.10+ |

---

## Setup

```bash
git clone https://github.com/yourusername/ai-resume-analyzer
cd ai-resume-analyzer
pip install -r requirements.txt
python -m spacy download en_core_web_md
```

Create a `.env` file:
```
OPENAI_API_KEY=your_key_here
```

Run:
```bash
streamlit run app.py
```

---

## Project Structure

```
ai-resume-analyzer/
├── app.py                      # Streamlit entry point
├── parser/
│   ├── resume_parser.py        # PDF/DOCX text extraction
│   └── skill_extractor.py      # spaCy NER + skill ontology
├── matching/
│   ├── embedder.py             # OpenAI embeddings
│   ├── matcher.py              # FAISS semantic job matching
│   └── scorer.py               # Section scoring logic
├── feedback/
│   ├── analyzer.py             # GPT-4 feedback chain
│   └── prompts.py              # Prompt templates
├── data/
│   └── skill_ontology.json     # Curated skill taxonomy
├── assets/                     # Project screenshots
├── requirements.txt
└── .env.example
```

---

## Why I Built This

The job search process has a real information asymmetry problem: candidates don't know what ATS systems and recruiters are scanning for, so they submit resumes that are actually good but get filtered out on keywords and formatting. I wanted to build something that closes that gap — using the same NLP and LLM techniques used in real hiring systems, applied to the candidate's side of the equation.

It also pushed me on document parsing edge cases (inconsistent PDF formatting, multi-column layouts), NLP entity recognition tuning, and prompt design for structured evaluation outputs.

---

## Skills Demonstrated

`Python` · `OpenAI API` · `spaCy` · `NLP` · `FAISS` · `Streamlit` · `Document Parsing` · `Prompt Engineering`
