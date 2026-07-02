# 🤖 AI-Powered Resume Screening & Candidate Ranking System

### 📝 Project Assignment Details
* **Task ID:** AI-2 
* **Domain:** Artificial Intelligence / Machine Learning Internship
* **Submission Date:** July 2, 2026

---

## 📌 Project Overview
This project is an automated enterprise talent acquisition dashboard built with **Python** and **Streamlit**. It allows recruiters to process, analyze, and rank multiple candidate PDF resumes simultaneously against specific job descriptions. 

By utilizing semantic understanding via the **Google Gemini API** (using the `gemini-2.5-flash` model), the application eliminates manual keyword searching and evaluates candidate profiles based on deep contextual alignment.

---

## 🚀 Key Core & Bonus Features

* **📄 Batch PDF text extraction:** Upload and parse multiple resume profiles at once via the `pypdf` layer.
* **🏆 Candidate Leaderboard:** Generates real-time structural match scores (0-100%) and ranks applicants instantly.
* **🎯 Candidate Skill Gap Analysis:** Automatically isolates critical technical requirements missing from the applicant's profile.
* **💡 Resume Improvement Suggestions:** Formulates actionable feedback to guide candidates on optimizing their layout and content.
* **❓ Tailored Interview Question Generation:** Leverages the AI to design custom interview prompts based on the gaps identified in the candidate's profile.
* **👥 Candidate Talent Clustering:** Automatically groups applicants into descriptive talent pools (e.g., *Senior Tech Lead*, *Entry-Level Developer*, *Data & Analytics*).
* **🔄 Multi-Job Candidate Matching:** Contrasts applicant metrics against alternative employment tracks to find alternative role fits.
* **💬 Recruiter AI Chat Assistant:** Features an interactive conversational assistant in the sidebar to let recruiters query and talk directly to their uploaded pool data.
* **📥 Structured CSV Export:** Download full computed data tables with a single click.

---

## 🛠️ How to Setup & Run Locally

### 1. Install Dependencies
Open your PyCharm or system terminal and run:
```bash
pip install streamlit pypdf google-generativeai pandas

2. Start the Application
Run the Streamlit server from your terminal:
streamlit run app.py
The local dashboard interface will open automatically at http://localhost:8501.
🕹️ How to Use the System
To evaluate and screen a batch of candidate profiles, follow this step-by-step operational flow:

🔑 API Key Input: Enter your active Google AI Studio Gemini API Key into the left sidebar profile slot.

📋 Setup Job Profile: Paste your detailed talent role specifications directly inside the Target Job Description text area box.

📤 Upload Files: Drag and drop or browse to submit your candidate applicant PDF files inside the upload container drop-zone.

🚀 Run Engine: Click the Analyze and Rank Resumes deployment button to execute parsing and populate the analytics cards.

💬 Interact: Toggle dropdown selectors to review isolated applicant portfolios, or chat live with your data using the contextual sidebar chatbot!

