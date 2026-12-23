# 🚀 AI Job Search & Resume Assistant

An AI-powered career assistant that analyses resumes, evaluates job compatibility, discovers relevant job opportunities, and provides intelligent career recommendations.

## 📌 Project Overview

The AI Job Search & Resume Assistant helps job seekers improve their resumes and discover suitable career opportunities.

It combines AI-powered resume analysis, automated job searching, skill matching, and career recommendations in one platform.

## ✨ Key Features

- **Resume Upload:** Upload PDF resumes and extract text automatically.
- **Skill Extraction:** Identify technical skills from resumes.
- **Job Description Analysis:** Compare resumes against job descriptions.
- **Resume Compatibility:** Calculate job compatibility percentages.
- **AI Resume Analysis:** Identify strengths, weaknesses, and improvement areas.
- **Automated Job Search:** Search opportunities using resume skills or selected job roles.
- **Multiple Job Sources:** Aggregate opportunities from Youth4work and JSearch.
- **Smart Job Ranking:** Rank opportunities based on resume compatibility.
- **Fresher-Friendly Detection:** Highlight suitable entry-level opportunities and internships.
- **Career Recommendations:** Generate suitable career paths using AI.
- **Favourite Jobs:** Save and manage interesting opportunities.
- **Search History:** Track previous job searches.
- **Resume Improvement:** Get AI-powered suggestions to improve ATS compatibility.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming |
| Streamlit | Web application interface |
| OpenAI API | AI-powered analysis |
| LangChain | LLM integration |
| LangGraph | Agent workflow |
| PyMuPDF | PDF text extraction |
| Pandas | Data processing |
| Requests | API integration |
| JSearch API | Job search |
| Youth4work API | Job search |

## 📂 Project Structure

```text
AI_Job_Search_Assistant/
│
├── agents/
│   ├── career_agent.py
│   ├── job_agent.py
│   └── resume_improvement_agent.py
│
├── database/
│   └── db.py
│
├── utils/
│   ├── job_matcher.py
│   ├── job_search.py
│   ├── jsearch.py
│   └── resume_parser.py
│
├── app.py
├── requirements.txt
├── .gitignore
├── README.md
└── .env
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/SaiTeja13-max/AI-Job-Search-Resume-Assistant.git
```

### 2. Navigate to the project folder

```bash
cd AI-Job-Search-Resume-Assistant
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the environment

Windows:

```bash
.venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure API keys

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key
JSEARCH_API_KEY=your_jsearch_api_key
```

Never upload your actual API keys to GitHub.

### 7. Run the application

```bash
python -m streamlit run app.py
```

The application will open in your browser.

## 🎯 Project Objectives

- Simplify resume analysis.
- Improve job-search efficiency.
- Identify skill gaps.
- Recommend suitable career paths.
- Help freshers discover relevant opportunities.
- Improve resume quality and ATS compatibility.

## 🔮 Future Enhancements

- User authentication and profile management.
- Persistent database storage.
- Advanced semantic job matching.
- More job-search integrations.
- Resume PDF report generation.
- Automated job alerts.
- Personalized application tracking.

## 👨‍💻 Author

**Sai Teja**

GitHub: [SaiTeja13-max](https://github.com/SaiTeja13-max)

---

⭐ If you find this project interesting, consider giving it a star!