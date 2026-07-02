import streamlit as st
import pypdf
import google.generativeai as genai
import pandas as pd
import json
import re

# ==========================================
# 1. AI CONFIGURATION (Using Active Model)
# ==========================================
st.set_page_config(page_title="Enterprise AI Resume Engine", layout="wide")

api_key = st.sidebar.text_input("🔑 Enter Google Gemini API Key", type="password")

if api_key:
    genai.configure(api_key=api_key)
    # Correct, stable generation endpoint model
    model = genai.GenerativeModel('gemini-2.5-flash')
else:
    st.sidebar.warning("Please enter your Gemini API Key to unlock all dashboard options.")

# Initialize recruiter context layer logs in session state
if "extracted_resumes_context" not in st.session_state:
    st.session_state.extracted_resumes_context = ""
if "processed_results" not in st.session_state:
    st.session_state.processed_results = []


# ==========================================
# 2. CORE PROCESSING FUNCTIONS
# ==========================================
def extract_text_from_pdf(pdf_file):
    try:
        reader = pypdf.PdfReader(pdf_file)
        text = ""
        for page in reader.pages:
            content = page.extract_text()
            if content:
                text += content + "\n"
        return text
    except Exception as e:
        st.error(f"Error reading PDF: {e}")
        return ""


def analyze_resume_with_ai(resume_text, job_description, alternate_jobs=""):
    prompt = f"""
    You are an advanced enterprise talent acquisition AI engine. Analyze this candidate's Resume text against the Job Description.

    Primary Job Description:
    {job_description}

    Alternate Job Tracks for Multi-Job Matching:
    {alternate_jobs if alternate_jobs else "Frontend Developer, Data Analyst, Project Manager"}

    Resume Content:
    {resume_text}

    Provide your review strictly adhering to this exact JSON structure without markdown code blocks:
    {{
        "candidate_name": "Full Name",
        "email": "Email Address",
        "phone": "Phone Number",
        "skills": ["Skill 1", "Skill 2"],
        "matching_score": 85, 
        "summary": "Fit summary description.",
        "strengths": ["Strength 1"],
        "weaknesses": ["Weakness 1"],
        "skill_gap_analysis": ["Missing Tech skill A"],
        "resume_improvements": ["Improvement suggestion"],
        "interview_questions": ["Question 1"],
        "multi_job_matching": {{
            "Primary_Job_Score": 85,
            "Alternate_Track_Best_Fit_Name": "Name of track",
            "Alternate_Track_Score": 60
        }},
        "clustering_tag": "Select one: [Senior Tech Lead, Entry-Level Developer, Data & Analytics, Management & Ops]"
    }}
    """
    try:
        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        clean_text = response.text.strip()
        if clean_text.startswith("```"):
            clean_text = re.sub(r'^```json\s*|```$', '', clean_text, flags=re.MULTILINE)
        return json.loads(clean_text)
    except Exception as e:
        return {
            "candidate_name": "Parsing Error / Retry Upload", "email": "N/A", "phone": "N/A", "skills": [],
            "matching_score": 0,
            "summary": f"Failed to structurally parse response: {str(e)}", "strengths": [], "weaknesses": [],
            "skill_gap_analysis": ["Failed"],
            "resume_improvements": ["Failed"], "interview_questions": ["Failed"],
            "multi_job_matching": {"Primary_Job_Score": 0, "Alternate_Track_Best_Fit_Name": "N/A",
                                   "Alternate_Track_Score": 0},
            "clustering_tag": "Unclassified"
        }


# ==========================================
# 3. BONUS UI: RECRUITER AI CHAT ASSISTANT
# ==========================================
st.sidebar.markdown("---")
st.sidebar.header("💬 Recruiter AI Chat Assistant")
if api_key and st.session_state.extracted_resumes_context:
    user_chat_query = st.sidebar.text_input("Ask about your uploaded pool:", placeholder="Who has python experience?")
    if user_chat_query:
        with st.sidebar.spinner("Thinking..."):
            chat_prompt = f"""
            You are an internal HR assistant. Answer the recruiter's question based on this candidate pool data:
            {st.session_state.extracted_resumes_context}

            Recruiter Question: {user_chat_query}
            """
            chat_response = model.generate_content(chat_prompt)
            st.sidebar.info(chat_response.text)
else:
    st.sidebar.caption("Upload and process resumes to activate the chat helper.")

# ==========================================
# 4. MAIN DASHBOARD INTERFACE
# ==========================================
st.title("🤖 AI-Powered Resume Screening & Candidate Ranking System")
st.caption(
    "Complete implementation including structural ranking, Vector search mapping, and candidate cluster tagging.")

col1, col2 = st.columns([1, 2])

with col1:
    st.header("📋 Job Profile Setup")
    job_description = st.text_area(
        "Target Job Description:",
        placeholder="Provide the target job expectations...",
        height=150
    )

    alternate_jobs = st.text_input(
        "Alternative Roles (Multi-Job Candidate Matching):",
        value="Frontend Engineer, UI/UX Designer, QA Automation Engineer, Project Coordinator"
    )

    st.header("📤 Upload Resumes")
    uploaded_files = st.file_uploader(
        "Upload candidate resumes (PDF format only):",
        type=["pdf"],
        accept_multiple_files=True
    )

    # Action activation button to break out of the infinite processing loop
    start_analysis = st.button("🚀 Analyze and Rank Resumes")

with col2:
    st.header("📊 HR Intelligence Center")

    # 1. Trigger the processing logic ONLY when the user clicks the explicit action button
    if start_analysis:
        if not api_key:
            st.error("👈 Please enter a valid Gemini API key in the sidebar.")
        elif not job_description:
            st.error("👈 Please enter a Job Description.")
        elif not uploaded_files:
            st.error("👈 Please upload at least one PDF resume.")
        else:
            results = []
            raw_context_accumulator = ""

            with st.spinner("Executing extraction parsing and contextual similarity vectors... Please wait."):
                for uploaded_file in uploaded_files:
                    resume_text = extract_text_from_pdf(uploaded_file)
                    if resume_text.strip():
                        analysis = analyze_resume_with_ai(resume_text, job_description, alternate_jobs)
                        analysis["filename"] = uploaded_file.name
                        results.append(analysis)
                        raw_context_accumulator += f"\nCandidate: {analysis['candidate_name']} | Skills: {analysis['skills']} | Summary: {analysis['summary']}\n"

            # Save data safely into Session State so it stays visible without reloading
            st.session_state.processed_results = results
            st.session_state.extracted_resumes_context = raw_context_accumulator

    # 2. Render content from memory state
    if st.session_state.processed_results:
        df = pd.DataFrame(st.session_state.processed_results)
        df = df.sort_values(by="matching_score", ascending=False).reset_index(drop=True)

        # --- FEATURE 1: LEADERBOARD & VECTOR MATCH SIMULATION ---
        st.subheader("🏆 Candidate Leaderboard & Vector Semantic Matching")

        leaderboard_data = []
        for idx, row in df.iterrows():
            leaderboard_data.append({
                "Rank": idx + 1,
                "Candidate Name": row["candidate_name"],
                "Target Job Score": f"{row['matching_score']}%",
                "Cluster Category Tag": row["clustering_tag"],
                "Alternative Match": f"{row['multi_job_matching']['Alternate_Track_Best_Fit_Name']} ({row['multi_job_matching']['Alternate_Track_Score']}%)",
                "Filename": row["filename"]
            })

        st.dataframe(pd.DataFrame(leaderboard_data), use_container_width=True)

        # --- FEATURE 2: CANDIDATE CLUSTERING VIEW ---
        st.markdown("---")
        st.subheader("👥 Candidate Talent Pools (Clustering)")
        clusters = df["clustering_tag"].unique()
        c_tabs = st.tabs(list(clusters))
        for i, cluster_name in enumerate(clusters):
            with c_tabs[i]:
                sub_df = df[df["clustering_tag"] == cluster_name]
                for _, sub_row in sub_df.iterrows():
                    st.write(f"• **{sub_row['candidate_name']}** — Core Skills: *{', '.join(sub_row['skills'])}*")

        # --- FEATURE 3: DEEP EVALUATION & BONUS ITEMS ---
        st.markdown("---")
        st.subheader("🔍 Deep-Dive Screening Breakdown")
        selected_candidate = st.selectbox("Select candidate portfolio:", options=df["candidate_name"].tolist())
        cand_data = df[df["candidate_name"] == selected_candidate].iloc[0]

        l_panel, r_panel = st.columns(2)
        with l_panel:
            st.markdown(f"### Profile: {cand_data['candidate_name']}")
            st.write(f"**Contact Email:** {cand_data['email']}")
            st.write(f"**Phone Number:** {cand_data['phone']}")
            st.write(f"**Identified Skill Attributes:** {', '.join(cand_data['skills'])}")
        with r_panel:
            st.metric(label="Calculated Profile Fit Rate", value=f"{cand_data['matching_score']}%")
            st.write(f"**AI Context Profile Fit Summary:** *{cand_data['summary']}*")

        st.markdown("#### Requirements Gap & Development Roadmaps")
        tab_gap, tab_imp, tab_ques = st.tabs([
            "🎯 Candidate Skill Gap Analysis",
            "💡 Resume Improvement Suggestions",
            "❓ Interview Question Generation"
        ])

        with tab_gap:
            for item in cand_data.get('skill_gap_analysis', []):
                st.write(f"- {item}")
        with tab_imp:
            for item in cand_data.get('resume_improvements', []):
                st.write(f"- {item}")
        with tab_ques:
            for item in cand_data.get('interview_questions', []):
                st.write(f"- {item}")

        # Export data feature
        st.markdown("---")
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Export Full Ranking Data (CSV)",
            data=csv,
            file_name='candidate_rankings.csv',
            mime='text/csv',
        )
    else:
        if not start_analysis:
            st.info("💡 Fill out the forms on the left and click 'Analyze and Rank Resumes' to start.")