import requests

API_URL = "https://mcp.youth4work.com/api/v1/public/tools/search_jobs"


# Map resume skills to suitable job roles
SKILL_ROLE_MAP = {
    "python": ["Python Developer", "Data Analyst"],
    "sql": ["SQL Developer", "Data Analyst"],
    "machine learning": ["Machine Learning Intern", "ML Engineer"],
    "deep learning": ["AI Intern", "Machine Learning Intern"],
    "data science": ["Data Science Intern", "Data Scientist"],
    "excel": ["Data Analyst", "Business Analyst"],
    "power bi": ["Power BI Developer", "Data Analyst"],
    "pandas": ["Python Developer", "Data Analyst"],
    "tensorflow": ["AI Intern", "ML Engineer"],
    "pytorch": ["AI Intern", "ML Engineer"],
    "java": ["Java Developer"],
    "javascript": ["Web Developer"],
    "react": ["Frontend Developer"],
    "html": ["Web Developer"],
    "css": ["Web Developer"],
    "django": ["Python Developer"],
    "flask": ["Python Developer"],
    "aws": ["Cloud Engineer"],
    "c++": ["Software Developer"],
    "git": ["Software Developer"]
}


def get_suitable_roles(resume_skills):

    suitable_roles = []

    for skill in resume_skills:

        skill_lower = skill.lower()

        for key, roles in SKILL_ROLE_MAP.items():

            if key == skill_lower or key in skill_lower:

                suitable_roles.extend(roles)

    # Remove duplicate roles
    return list(dict.fromkeys(suitable_roles))[:6]


def fetch_jobs(query, city="", job_type="internship"):

    all_jobs = []
    seen_jobs = set()

    for page in range(1, 4):

        payload = {
            "query": query,
            "city": city,
            "type": job_type,
            "page": page
        }

        response = requests.post(
            API_URL,
            json=payload,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        jobs = data.get("results", [])

        for job in jobs:

            unique_key = (
                job.get("id")
                or job.get("url")
                or (
                    job.get("title"),
                    job.get("company"),
                    job.get("city")
                )
            )

            if unique_key not in seen_jobs:

                seen_jobs.add(unique_key)
                all_jobs.append(job)

        if not data.get("hasMore", False):
            break

    return all_jobs


def search_jobs(query, city="", job_type="full-time"):

    search_keywords = {
        "Python Developer": ["python", "Python Developer"],
        "Data Analyst": ["data analyst", "data analysis"],
        "Data Scientist": ["data science", "data scientist"],
        "Machine Learning Engineer": ["machine learning", "ML"],
        "AI Engineer": ["artificial intelligence", "AI"],
        "Java Developer": ["java", "Java Developer"],
        "Web Developer": ["web developer", "HTML"],
        "SQL Developer": ["SQL", "SQL Developer"],
        "Business Analyst": ["business analyst", "business analysis"]
    }

    keywords = search_keywords.get(query, [query])

    all_jobs = []
    seen_jobs = set()

    for keyword in keywords:

        jobs = fetch_jobs(
            query=keyword,
            city=city,
            job_type=job_type
        )

        for job in jobs:

            unique_key = (
                job.get("id")
                or job.get("url")
                or (
                    job.get("title"),
                    job.get("company"),
                    job.get("city")
                )
            )

            if unique_key not in seen_jobs:
                seen_jobs.add(unique_key)
                all_jobs.append(job)

    return all_jobs

def search_jobs_for_resume(resume_skills, city=""):

    suitable_roles = get_suitable_roles(resume_skills)

    # Use extracted skills if no roles are identified
    if not suitable_roles:
        suitable_roles = resume_skills[:5]

    all_jobs = []
    seen_jobs = set()

    # Prioritize internships, then full-time opportunities
    job_types = ["internship", "full-time"]

    for role in suitable_roles:

        for job_type in job_types:

            jobs = fetch_jobs(
                query=role,
                city=city,
                job_type=job_type
            )

            for job in jobs:

                unique_key = (
                    job.get("id")
                    or job.get("url")
                    or (
                        job.get("title"),
                        job.get("company"),
                        job.get("city")
                    )
                )

                if unique_key not in seen_jobs:

                    seen_jobs.add(unique_key)
                    all_jobs.append(job)

    # Put internships before other jobs
    all_jobs.sort(
        key=lambda job: (
            0 if "intern" in str(job.get("type", "")).lower()
            else 1
        )
    )

    return all_jobs