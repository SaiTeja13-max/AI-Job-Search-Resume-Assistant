
import streamlit as st
import pymupdf
import hashlib

from utils.job_matcher import (
    extract_skills,
    calculate_match,
    generate_recommendations
)

from utils.job_search import (
    get_suitable_roles,
    search_jobs
)
from utils.jsearch import search_jsearch_jobs
from agents.resume_improvement_agent import improve_resume
from agents.job_agent import analyze_resume
from agents.career_agent import recommend_careers

def rank_jobs(jobs, resume_skills):

    for job in jobs:

        description = " ".join([
            str(job.get("title", "")),
            str(job.get("skills", "")),
            str(job.get("description", "")),
            str(job.get("experience", ""))
        ])

        match_score, missing_skills = calculate_match(
            resume_skills,
            description
        )

        job["match_score"] = match_score
        job["missing_skills"] = missing_skills

        experience = str(job.get("experience", "")).lower()
        job_type = str(job.get("type", "")).lower()

        fresher_keywords = [
            "fresher",
            "entry level",
            "entry-level",
            "no experience",
            "0 years",
            "0-1 years"
        ]

        job["fresher_friendly"] = (
            any(word in experience for word in fresher_keywords)
            or "intern" in job_type
        )

    jobs.sort(
        key=lambda job: (
            job["match_score"],
            job["fresher_friendly"]
        ),
        reverse=True
    )

    return jobs


# ---------------------------------
# PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="AI Job Search & Resume Assistant",
    page_icon="💼",
    layout="wide"
)

# PROFESSIONAL UI DESIGN

st.markdown("""
<style>

/* ===== MAIN APPLICATION ===== */

.stApp {
    background-color: #f5f7fc;
    color: #1e293b;
}

[data-testid="stAppViewContainer"] {
    background-color: #f5f7fc;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1200px;
}

/* ===== HEADINGS ===== */

h1 {
    color: #142b4a !important;
    font-size: 2.5rem !important;
    font-weight: 800 !important;
}

h2 {
    color: #17365d !important;
    font-weight: 750 !important;
}

h3, h4 {
    color: #24476b !important;
    font-weight: 700 !important;
}

/* ===== GENERAL TEXT ===== */

.stApp p,
.stApp li,
.stApp label {
    color: #334155;
}

/* ===== PRIMARY BUTTONS ===== */

.stButton > button {
    background: #2563eb !important;
    color: #ffffff !important;
    border: 1px solid #2563eb !important;
    border-radius: 9px !important;
    padding: 0.55rem 1.2rem !important;
    font-weight: 650 !important;
    min-height: 42px;
    transition: all 0.2s ease;
}

.stButton > button p,
.stButton > button span {
    color: #ffffff !important;
}

.stButton > button:hover {
    background: #1d4ed8 !important;
    border-color: #1d4ed8 !important;
    box-shadow: 0 3px 10px rgba(37, 99, 235, 0.2);
}

.stButton > button:focus {
    color: white !important;
    border-color: #1d4ed8 !important;
}

/* ===== VIEW JOB / APPLY BUTTON ===== */

.stLinkButton > a {
    background: #2563eb !important;
    color: #ffffff !important;
    border: 1px solid #2563eb !important;
    border-radius: 8px !important;
    padding: 11px 22px !important;
    font-size: 15px !important;
    font-weight: 700 !important;
    text-decoration: none !important;
    box-shadow: 0 2px 5px rgba(37, 99, 235, 0.15);
}

.stLinkButton > a p,
.stLinkButton > a span {
    color: #ffffff !important;
    font-weight: 700 !important;
}

.stLinkButton > a:hover {
    background: #1d4ed8 !important;
    border-color: #1d4ed8 !important;
    color: #ffffff !important;
}

/* ===== SAVE TO FAVOURITES BUTTON ===== */

.stButton > button {
    background: #ffffff !important;
    color: #2563eb !important;
    border: 2px solid #2563eb !important;
    border-radius: 8px !important;
    font-weight: 700 !important;
}

.stButton > button p,
.stButton > button span {
    color: #2563eb !important;
}

.stButton > button:hover {
    background: #eff6ff !important;
    border-color: #1d4ed8 !important;
}

/* ===== FILE UPLOADER ===== */

[data-testid="stFileUploader"] {
    background-color: #ffffff !important;
    border: 1px solid #dbe4f0 !important;
    border-radius: 12px !important;
    padding: 15px !important;
}

[data-testid="stFileUploaderDropzone"] {
    background-color: #f8fafc !important;
    border: 2px dashed #93b4e8 !important;
    border-radius: 10px !important;
}

[data-testid="stFileUploaderDropzone"] * {
    color: #334155 !important;
}

[data-testid="stFileUploaderDropzone"] button {
    background-color: #2563eb !important;
    color: white !important;
    border: none !important;
    border-radius: 7px !important;
}

[data-testid="stFileUploaderDropzone"] button * {
    color: white !important;
}

/* ===== INPUT FIELDS ===== */

.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    background-color: #ffffff !important;
    color: #1e293b !important;
    border-radius: 8px !important;
}

.stTextInput input,
.stTextArea textarea {
    border: 1px solid #cbd5e1 !important;
}

/* ===== BRIGHT CORPORATE JOB CARDS ===== */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #ffffff !important;
    border: 1px solid #cbd5e1 !important;
    border-left: 6px solid #2563eb !important;
    border-radius: 12px !important;
    padding: 22px !important;
    margin-bottom: 20px !important;
    box-shadow: 0 3px 10px rgba(30, 64, 175, 0.07) !important;
}

/* Job Titles */
div[data-testid="stVerticalBlockBorderWrapper"] h3 {
    color: #12346b !important;
    font-size: 23px !important;
    font-weight: 800 !important;
}

/* Job Information */
div[data-testid="stVerticalBlockBorderWrapper"] p {
    color: #334155 !important;
    font-size: 15px !important;
}

/* Compatibility Score */
div[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMetricValue"] {
    color: #2563eb !important;
    font-size: 28px !important;
    font-weight: 800 !important;
}

/* Apply Button */
div[data-testid="stVerticalBlockBorderWrapper"] .stLinkButton a {
    background: #2563eb !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 700 !important;
}

/* Hover Effect */
div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: #2563eb !important;
    box-shadow: 0 6px 18px rgba(37, 99, 235, 0.14) !important;
}/* ===== NOTIFICATIONS ===== */

div[data-testid="stAlert"] {
    background-color: #eff6ff !important;
    border: 1px solid #bfdbfe !important;
    border-radius: 10px !important;
}

div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span {
    color: #1e40af !important;
}

/* ===== SUCCESS MESSAGES ===== */

div[data-testid="stAlert"][kind="success"] {
    background-color: #ecfdf5 !important;
    border-color: #a7f3d0 !important;
}

div[data-testid="stAlert"][kind="success"] p,
div[data-testid="stAlert"][kind="success"] span {
    color: #065f46 !important;
}

/* ===== PROFESSIONAL DASHBOARD CARDS ===== */

div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #ffffff, #f8faff) !important;
    border: 1px solid #dbe5f2 !important;
    border-radius: 14px !important;
    padding: 22px 16px !important;
    min-height: 125px;
    box-shadow: 0 4px 12px rgba(30, 64, 175, 0.06);
    transition: 0.2s ease;
}

div[data-testid="stMetric"]:hover {
    border-color: #60a5fa !important;
    box-shadow: 0 7px 18px rgba(37, 99, 235, 0.12);
}

div[data-testid="stMetricLabel"] {
    color: #64748b !important;
    font-weight: 650 !important;
    font-size: 14px !important;
}

div[data-testid="stMetricValue"] {
    color: #1d4ed8 !important;
    font-size: 27px !important;
    font-weight: 800 !important;
}

div[data-testid="stMetricDelta"] {
    font-size: 12px !important;
}

/* ===== SIDEBAR ===== */

section[data-testid="stSidebar"] {
    background-color: #eaf1fb !important;
    border-right: 1px solid #dbe4f0;
}

section[data-testid="stSidebar"] * {
    color: #1e293b;
}

/* ===== DIVIDERS ===== */

hr {
    border-color: #dbe4f0 !important;
    margin-top: 25px;
    margin-bottom: 25px;
}

/* ===== EXPANDERS ===== */

div[data-testid="stExpander"] {
    background-color: #ffffff !important;
    border: 1px solid #dbe4f0 !important;
    border-radius: 10px !important;
}

/* RESUME COMPATIBILITY SCORE */

div[data-testid="stMetric"] {
    background-color: #eff6ff !important;
    border: 1px solid #93c5fd !important;
    border-radius: 12px !important;
    padding: 20px !important;
}

div[data-testid="stMetricLabel"] {
    color: #334155 !important;
    font-weight: 700 !important;
}

div[data-testid="stMetricValue"] {
    color: #2563eb !important;
    font-size: 32px !important;
    font-weight: 800 !important;
}

/* ===== FRESHER FRIENDLY BADGE ===== */

div[data-testid="stAlert"][kind="success"] {
    background-color: #dcfce7 !important;
    border: 1px solid #86efac !important;
    border-radius: 8px !important;
}

div[data-testid="stAlert"][kind="success"] p,
div[data-testid="stAlert"][kind="success"] span {
    color: #166534 !important;
    font-weight: 700 !important;
}

/* ===== MISSING SKILLS DISPLAY ===== */

div[data-testid="stVerticalBlockBorderWrapper"] p {
    line-height: 1.7;
    font-size: 14px;
}

/* ===== PROFESSIONAL JOB CARDS ===== */

div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 14px !important;
    border: 1px solid #dbe5f2 !important;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06) !important;
    transition: 0.2s ease-in-out;
}

div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: #60a5fa !important;
    box-shadow: 0 7px 20px rgba(37, 99, 235, 0.10) !important;
}

/* Better section spacing */

h2 {
    margin-top: 25px !important;
    margin-bottom: 18px !important;
}

</style>
""", unsafe_allow_html=True)
# PROFESSIONAL SIDEBAR NAVIGATION

st.sidebar.markdown("""
<style>

/* Sidebar background */
section[data-testid="stSidebar"] {
    background: #111c35 !important;
}

/* Sidebar text */
section[data-testid="stSidebar"] * {
    color: #e2e8f0;
}

/* Sidebar title */
section[data-testid="stSidebar"] h1 {
    color: #ffffff !important;
    font-size: 23px !important;
}

/* Navigation links */
section[data-testid="stSidebar"] a {
    display: block;
    background: #1e2c49;
    color: #e2e8f0 !important;
    padding: 11px 14px;
    margin-bottom: 9px;
    border-radius: 9px;
    text-decoration: none !important;
    font-size: 14px;
    font-weight: 600;
    border: 1px solid #30415f;
    transition: 0.2s;
}

section[data-testid="stSidebar"] a:hover {
    background: #2563eb;
    color: #ffffff !important;
    border-color: #60a5fa;
}

</style>
""", unsafe_allow_html=True)

st.sidebar.markdown("""
# 🚀 AI Assistant

**Your Career Dashboard**

---
### 📌 MAIN MENU

<a href="#1-upload-your-resume">📄 Resume Upload</a>

<a href="#2-extracted-resume-skills">🧠 Resume Skills</a>

<a href="#3-job-description-analysis">📋 Job Description</a>

<a href="#4-job-match-results">📊 Match Results</a>

<a href="#6-automated-job-search">🔎 Job Search</a>

<a href="#recommended-jobs">💼 Recommended Jobs</a>

---

### 🤖 AI FEATURES

<a href="#8-ai-powered-career-recommendations">🎯 Career Recommendations</a>

<a href="#11-advanced-resume-improvement">✨ Resume Improvement</a>

---

### ⭐ MY ACTIVITY

<a href="#favourite-jobs">⭐ Favourite Jobs</a>

<a href="#10-job-search-history">📚 Search History</a>

---

""", unsafe_allow_html=True)

st.sidebar.caption("AI-Powered Career Assistant")
st.sidebar.caption("Version 1.0")


st.title("💼 AI Job Search & Resume Assistant")
st.write(
    "Upload your resume, analyse your skills, "
    "and discover suitable job opportunities."
)


# ---------------------------------
# SESSION STATE
# ---------------------------------

defaults = {
    "resume_text": "",
    "resume_skills": [],
    "resume_name": "",
    "file_hash": None,
    "match_result": None,
    "missing_skills": [],
    "recommendations": [],
    "ai_result": None,
    "resume_jobs": [],
    "resume_search_done": False,
    "searched_roles": [],
    "favorite_jobs": [],
    "search_history": []
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# PROFESSIONAL DASHBOARD HEADER

st.markdown("""
<style>

.welcome-banner {
    background: linear-gradient(120deg, #142b4a, #2563eb);
    padding: 35px;
    border-radius: 16px;
    margin: 15px 0 30px 0;
}

.welcome-banner h1 {
    color: #ffffff !important;
    font-size: 32px !important;
    margin-bottom: 15px !important;
}

.welcome-banner p {
    color: #e0ecff !important;
    font-size: 17px !important;
    line-height: 1.7;
}

</style>

<div class="welcome-banner">
    <h1>🚀 Welcome to Your Career Dashboard</h1>
    <p>
        Analyse your resume, discover matching job opportunities,
        explore career recommendations and improve your professional profile.
    </p>
</div>
""", unsafe_allow_html=True)


# DASHBOARD DISPLAY PLACEHOLDER

dashboard_placeholder = st.empty()

# ---------------------------------
# STEP 1: UPLOAD RESUME
# ---------------------------------

st.header("1. Upload Your Resume")

uploaded_file = st.file_uploader(
    "Upload your resume in PDF format",
    type=["pdf"]
)

if uploaded_file is not None:

    pdf_bytes = uploaded_file.getvalue()
    current_hash = hashlib.md5(pdf_bytes).hexdigest()

    if current_hash != st.session_state.file_hash:

        try:
            pdf_document = pymupdf.open(
                stream=pdf_bytes,
                filetype="pdf"
            )

            resume_text = ""

            for page in pdf_document:
                resume_text += page.get_text()

            pdf_document.close()

            if not resume_text.strip():
                st.error(
                    "No text found in this PDF. "
                    "Please upload a text-based PDF."
                )
            else:
                st.session_state.resume_text = resume_text
                st.session_state.resume_name = uploaded_file.name
                st.session_state.file_hash = current_hash

                st.session_state.resume_skills = extract_skills(
                    resume_text
                )

                # Reset results when a new resume is uploaded
                st.session_state.match_result = None
                st.session_state.missing_skills = []
                st.session_state.recommendations = []
                st.session_state.ai_result = None
                st.session_state.resume_jobs = []
                st.session_state.resume_search_done = False
                st.session_state.searched_roles = []

                st.success("Resume uploaded successfully!")

        except Exception as error:
            st.error(f"Error reading resume: {error}")

# DASHBOARD OVERVIEW

with dashboard_placeholder.container():

    st.divider()
    st.header("📊 Dashboard Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        resume_status = (
            "Uploaded ✅" if st.session_state.resume_text
            else "Pending ⏳"
        )
        st.metric("📄 Resume Status", resume_status)

    with col2:
        st.metric(
            "🧠 Skills Detected",
            len(st.session_state.resume_skills)
        )

    with col3:
        total_jobs = (
            len(st.session_state.resume_jobs)
            if st.session_state.resume_search_done else 0
        )
        st.metric("💼 Jobs Found", total_jobs)

    with col4:
        st.metric(
            "⭐ Favourite Jobs",
            len(st.session_state.favorite_jobs)
        )

    st.divider()

# ---------------------------------
# STEP 2: EXTRACTED SKILLS
# ---------------------------------

if st.session_state.resume_text:

    st.divider()
    st.header("2. Extracted Resume Skills")

    st.write("**Resume:**", st.session_state.resume_name)

    if st.session_state.resume_skills:

        st.write("Skills identified from your resume:")

        st.write(
            ", ".join(st.session_state.resume_skills)
        )

    else:
        st.warning(
            "No predefined skills were detected in your resume."
        )


# ---------------------------------
# STEP 3: JOB DESCRIPTION ANALYSIS
# ---------------------------------

if st.session_state.resume_text:

    st.divider()
    st.header("3. Job Description Analysis")

    job_description = st.text_area(
        "Paste the job description here",
        height=180,
        key="job_description_input"
    )

    if st.button("Analyse Job Description"):

        if job_description.strip():

            match_percentage, missing_skills = calculate_match(
                st.session_state.resume_skills,
                job_description
            )

            st.session_state.match_result = match_percentage
            st.session_state.missing_skills = missing_skills

            st.session_state.recommendations = (
                generate_recommendations(missing_skills)
            )

        else:
            st.warning("Please enter a job description.")


# ---------------------------------
# STEP 4: JOB MATCH RESULTS
# ---------------------------------

if st.session_state.match_result is not None:

    st.divider()
    st.header("4. Job Match Results")

    st.metric(
        "Resume Match Percentage",
        f"{st.session_state.match_result}%"
    )

    if st.session_state.missing_skills:

        st.write("**Missing Skills:**")

        st.write(
            ", ".join(st.session_state.missing_skills)
        )

    else:
        st.success("Your resume matches all detected job skills!")

    st.subheader("Recommendations")

    for recommendation in st.session_state.recommendations:
        st.write("•", recommendation)


# ---------------------------------
# STEP 5: AI RESUME ANALYSIS
# ---------------------------------

if st.session_state.resume_text:

    st.divider()
    st.header("5. AI-Powered Resume Analysis")

    if st.button("Generate AI Resume Analysis"):

        try:
            with st.spinner("AI is analysing your resume..."):

                description = st.session_state.get(
                    "job_description_input", ""
                )

                if not description.strip():
                    description = (
                        "Analyse this resume for general job "
                        "readiness, strengths, weaknesses and "
                        "suitable career opportunities."
                    )

                result = analyze_resume(
                    st.session_state.resume_text,
                    description
                )

                st.session_state.ai_result = result

        except Exception as error:
            st.error(f"AI analysis failed: {error}")

    if st.session_state.ai_result:

        st.write(st.session_state.ai_result)


# ---------------------------------
# STEP 6: AUTOMATED JOB SEARCH
# ---------------------------------

if st.session_state.resume_text:

    st.divider()
    st.header("6. Automated Job Search")

    st.write(
        "Find opportunities using your resume skills "
        "or search for a specific job role."
    )

    search_mode = st.selectbox(
        "Select Search Mode",
        [
            "Resume-Based Recommendations",
            "Search by Job Role"
        ]
    )

    selected_role = ""

    if search_mode == "Search by Job Role":

        job_role = st.selectbox(
            "Select Job Role",
            [
                "Data Analyst",
                "Python Developer",
                "Data Scientist",
                "Java Developer",
                "Web Developer",
                "Machine Learning Engineer",
                "AI Engineer",
                "Business Analyst",
                "SQL Developer",
                "Other"
            ]
        )

        if job_role == "Other":
            selected_role = st.text_input(
                "Enter Your Job Role"
            )
        else:
            selected_role = job_role

    preferred_city = st.selectbox(
        "Select Preferred Location",
        [
            "All India",
            "Bengaluru",
            "Chennai",
            "Hyderabad",
            "Pune",
            "Mumbai",
            "Delhi",
            "Gurugram",
            "Noida",
            "Kolkata",
            "Ahmedabad",
            "Kochi",
            "Thiruvananthapuram",
            "Coimbatore",
            "Mysuru",
            "Mangaluru",
            "Jaipur",
            "Indore",
            "Bhubaneswar",
            "Visakhapatnam",
            "Nagpur",
            "Surat",
            "Vadodara",
            "Chandigarh",
            "Mohali",
            "Lucknow",
            "Kanpur",
            "Madurai",
            "Tiruchirappalli",
            "Vijayawada",
            "Tirupati",
            "Nashik",
            "Thane",
            "Gandhinagar",
            "Kozhikode",
            "Thrissur",
            "Warangal",
            "Guntur",
            "Rajahmundry",
            "Other"
        ]
    )

    custom_city = ""

    if preferred_city == "Other":
        custom_city = st.text_input(
            "Enter Your Preferred City",
            placeholder="Example: Mangalore"
        )

    final_city = (
        custom_city.strip()
        if preferred_city == "Other"
        else "" if preferred_city == "All India"
        else preferred_city
    )

    job_type = st.selectbox(
        "Select Job Category",
        [
            "full-time",
            "part-time",
            "internship",
            "work-from-home"
        ]
    )

    search_button = st.button(
        "Find Matching Opportunities"
    )

    if search_button:

        suitable_roles = []

        if search_mode == "Search by Job Role":

            if not selected_role.strip():
                st.warning("Please enter a job role.")

            else:
                suitable_roles = [selected_role.strip()]

        else:

            suitable_roles = get_suitable_roles(
                st.session_state.resume_skills
            )

            if not suitable_roles:
                suitable_roles = st.session_state.resume_skills[:5]

        if preferred_city == "Other" and not final_city:
            st.warning("Please enter a city.")

        elif suitable_roles:

            try:

                all_jobs = []
                seen_jobs = set()

                with st.spinner(
                    "Searching for suitable job opportunities..."
                ):

                    for role in suitable_roles:

                        # SOURCE 1: Youth4work
                        try:
                            youth_jobs = search_jobs(
                                query=role,
                                city=final_city,
                                job_type=job_type
                            )
                        except Exception as error:
                            st.warning(f"Youth4work search issue: {error}")
                            youth_jobs = []

                        # SOURCE 2: JSearch
                        try:
                            jsearch_jobs = search_jsearch_jobs(
                                query=role,
                                city=final_city,
                                job_type=job_type
                            )
                        except Exception as error:
                            st.warning(f"JSearch search issue: {error}")
                            jsearch_jobs = []

                        # COMBINE BOTH SOURCES
                        combined_jobs = youth_jobs + jsearch_jobs

                        for job in combined_jobs:

                            unique_key = (
                                    job.get("url")
                                    or job.get("id")
                                    or (
                                        job.get("title"),
                                        job.get("company"),
                                        job.get("city")
                                    )
                            )

                            if unique_key not in seen_jobs:
                                seen_jobs.add(unique_key)
                                all_jobs.append(job)

                all_jobs = rank_jobs(
                    all_jobs,
                    st.session_state.resume_skills
                )

                st.session_state.resume_jobs = all_jobs
                st.session_state.resume_search_done = True
                st.session_state.searched_roles = suitable_roles
                st.session_state.search_history.append({
                    "roles": suitable_roles.copy(),
                    "city": preferred_city,
                    "job_type": job_type
                })

            except Exception as error:

                st.session_state.resume_jobs = []
                st.session_state.resume_search_done = False

                st.error(f"Job search failed: {error}")

# ---------------------------------
# STEP 7: RECOMMENDED JOBS
# ---------------------------------

st.markdown('<div id="recommended-jobs"></div>', unsafe_allow_html=True)
if st.session_state.resume_search_done:

    st.divider()
    st.header("7. Recommended Jobs & Internships")

    st.write(
        "**Search Keywords:**",
        ", ".join(st.session_state.searched_roles)
    )

    jobs = st.session_state.resume_jobs

    if jobs:

        # Calculate compatibility for every job from both sources
        for job in jobs:

            description = " ".join([
                str(job.get("title", "")),
                str(job.get("skills", "")),
                str(job.get("description", "")),
                str(job.get("job_description", "")),
                str(job.get("summary", ""))
            ])

            match_score, missing_skills = calculate_match(
                st.session_state.resume_skills,
                description
            )

            job["match_score"] = match_score
            job["missing_skills"] = missing_skills

            experience = str(job.get("experience", "")).lower()
            job_type = str(job.get("type", "")).lower()

            fresher_keywords = [
                "fresher",
                "entry level",
                "entry-level",
                "no experience",
                "0 years",
                "0-1 years"
            ]

            job["fresher_friendly"] = (
                any(word in experience for word in fresher_keywords)
                or "intern" in job_type
                or "intern" in str(job.get("title", "")).lower()
            )

        # Rank all jobs together
        jobs.sort(
            key=lambda job: (
                job["match_score"],
                job["fresher_friendly"]
            ),
            reverse=True
        )

        st.success(f"Found {len(jobs)} opportunities!")

        for index, job in enumerate(jobs, start=1):

            with st.container(border=True):

                st.subheader(
                    f"{index}. {job.get('title', 'Job Title')}"
                )

                st.metric(
                    "Resume Compatibility",
                    f"{job['match_score']}%"
                )

                if job["fresher_friendly"]:
                    st.success("Fresher-Friendly Opportunity")

                st.write(
                    "**Company:**",
                    job.get("company", "Not specified")
                )

                st.write(
                    "**Source:**",
                    job.get("source", "Youth4work")
                )

                st.write(
                    "**Location:**",
                    job.get("city", "Not specified")
                )

                st.write(
                    "**Experience:**",
                    job.get("experience", "Not specified")
                )

                st.write(
                    "**Skills:**",
                    job.get("skills", "Not specified")
                )

                if job["missing_skills"]:

                    st.write(
                        "**Skills to improve:**",
                        ", ".join(job["missing_skills"])
                    )

                job_url = job.get("url")

                if job_url:
                    st.link_button(
                        "View Job / Apply",
                        job_url
                    )
                    # Save Job to Favourites
                    favorite_id = (
                            job.get("id")
                            or job.get("url")
                            or f"{job.get('title')}_{job.get('company')}"
                    )

                    is_favorite = any(
                        (
                                fav.get("id")
                                or fav.get("url")
                                or f"{fav.get('title')}_{fav.get('company')}"
                        ) == favorite_id
                        for fav in st.session_state.favorite_jobs
                    )

                    if not is_favorite:
                        if st.button("⭐ Save to Favourites", key=f"favorite_{index}"):
                            st.session_state.favorite_jobs.append(job)
                            st.success("Job added to favourites!")
                            st.rerun()
                    else:
                        st.success("⭐ Saved to Favourites")

    else:

        st.warning(
            "No opportunities found. "
            "Try another job role or location."
        )

# STEP 8: AI-Powered Career Recommendations

st.divider()
st.header("8. AI-Powered Career Recommendations")

if st.session_state.resume_text:

    st.write(
        "Discover career paths that match your resume, "
        "skills and experience."
    )

    if st.button("Generate Career Recommendations"):

        with st.spinner("AI is analysing your resume..."):

            try:
                career_result = recommend_careers(
                    st.session_state.resume_text
                )

                st.session_state.career_result = career_result

            except Exception as e:
                st.error(f"Career recommendation failed: {e}")

    if st.session_state.get("career_result"):

        st.success("Career recommendations generated!")

        st.markdown(
            st.session_state.career_result
        )

else:
    st.info("Please upload your resume first.")


# STEP 9: Favourite Jobs

st.markdown('<div id="favourite-jobs"></div>', unsafe_allow_html=True)
st.divider()
st.header("9. ⭐ My Favourite Jobs")

favorite_jobs = st.session_state.favorite_jobs

if favorite_jobs:

    st.success(f"You have saved {len(favorite_jobs)} jobs!")

    for index, job in enumerate(favorite_jobs):

        with st.container(border=True):

            st.subheader(job.get("title", "Job Title"))

            st.write("**Company:**", job.get("company", "Not specified"))
            st.write("**Location:**", job.get("city", "Not specified"))

            if job.get("url"):
                st.link_button(
                    "View Job / Apply",
                    job["url"],
                    key=f"favorite_apply_{index}"
                )

            if st.button(
                "Remove from Favourites",
                key=f"remove_favorite_{index}"
            ):
                st.session_state.favorite_jobs.pop(index)
                st.rerun()

else:
    st.info("You haven't saved any favourite jobs yet.")

# STEP 10: Job Search History

st.divider()
st.header("10. 📋 Job Search History")

if st.session_state.search_history:

    st.success(
        f"Total searches: {len(st.session_state.search_history)}"
    )

    for index, search in enumerate(
        reversed(st.session_state.search_history),
        start=1
    ):

        with st.container(border=True):

            st.subheader(f"Search {index}")

            st.write(
                "**Job Roles:**",
                ", ".join(search["roles"])
            )

            st.write("**Location:**", search["city"])

            st.write("**Job Category:**", search["job_type"].title())

else:
    st.info("No search history available yet.")

# STEP 11: Advanced Resume Improvement

st.divider()
st.header("11. 📝 Advanced Resume Improvement")

if st.session_state.resume_text:

    st.write(
        "Get detailed AI-powered feedback to improve "
        "your resume and ATS compatibility."
    )

    if st.button("Analyse & Improve My Resume"):

        with st.spinner("AI is analysing your resume..."):

            try:
                improvement_result = improve_resume(
                    st.session_state.resume_text
                )

                st.session_state.improvement_result = improvement_result

            except Exception as e:
                st.error(f"Resume analysis failed: {e}")

    if st.session_state.get("improvement_result"):

        st.success("Resume improvement analysis completed!")

        st.markdown(
            st.session_state.improvement_result
        )

else:
    st.info("Please upload your resume first.")
# ---------------------------------
# FOOTER
# ---------------------------------

st.divider()

st.caption(
    "AI Job Search & Resume Assistant | "
    "Built with Python, Streamlit and LangGraph"
)
