import streamlit as st
from parser.resume_parser import ResumeParser
from parser.skill_extractor import SkillExtractor
from matching.matcher import JobMatcher
from matching.scorer import ResumeScorer
from feedback.analyzer import FeedbackAnalyzer

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

st.title("📄 AI Resume Analyzer")
st.caption("Extract skills, match job requirements, get specific feedback — powered by NLP + GPT-4.")

with st.sidebar:
    st.header("Navigation")
    page = st.radio("", [
        "Dashboard",
        "Upload Resume",
        "Resume Analysis",
        "Skill Gap",
        "Job Matching"
    ])

if page == "Upload Resume" or page == "Dashboard":
    st.subheader("Upload Your Resume")
    
    col1, col2 = st.columns(2)
    
    with col1:
        resume_file = st.file_uploader(
            "Resume (PDF or DOCX)",
            type=["pdf", "docx"],
            help="Upload your resume in PDF or DOCX format"
        )
    
    with col2:
        job_description = st.text_area(
            "Target Job Description",
            height=200,
            placeholder="Paste the full job description here..."
        )
    
    if resume_file and job_description:
        with st.spinner("Parsing resume..."):
            parser = ResumeParser()
            resume_text = parser.extract(resume_file)
            
            extractor = SkillExtractor()
            extracted = extractor.extract(resume_text)
        
        st.success("Resume parsed successfully.")
        
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Skills Found", len(extracted["skills"]))
        col2.metric("Roles Detected", len(extracted["roles"]))
        col3.metric("Qualifications", len(extracted["qualifications"]))
        col4.metric("Years Experience", extracted.get("total_years", "N/A"))
        
        if st.button("Run Full Analysis", type="primary"):
            with st.spinner("Running semantic matching and generating feedback..."):
                matcher = JobMatcher()
                match_result = matcher.match(resume_text, job_description)
                
                scorer = ResumeScorer()
                scores = scorer.score(extracted, job_description)
                
                analyzer = FeedbackAnalyzer()
                feedback = analyzer.analyze(extracted, job_description, match_result)
            
            st.subheader("Resume Score")
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Overall Match", f"{match_result['overall_score']}%")
                for section, score in scores.items():
                    st.progress(score / 100, text=f"{section}: {score}%")
            
            with col2:
                st.subheader("Improvement Areas")
                for item in feedback["improvements"]:
                    priority_color = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}
                    icon = priority_color.get(item["priority"], "⚪")
                    with st.expander(f"{icon} {item['title']} — {item['priority']}"):
                        st.write(item["detail"])
            
            st.subheader("GPT-4 Analysis Summary")
            st.info(feedback["summary"])
            
            st.subheader("Keyword Gaps")
            gaps = match_result.get("keyword_gaps", [])
            if gaps:
                st.write(" · ".join([f"`{g}`" for g in gaps]))
            
            with st.expander("Extracted Skills Detail"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.write("**Technical Skills**")
                    for skill in extracted["skills"]:
                        st.write(f"• {skill['name']} ({skill['confidence']}%)")
                with col2:
                    st.write("**Experience**")
                    for role in extracted["roles"]:
                        st.write(f"• {role['title']} — {role['company']}")
                with col3:
                    st.write("**Qualifications**")
                    for qual in extracted["qualifications"]:
                        st.write(f"• {qual}")
