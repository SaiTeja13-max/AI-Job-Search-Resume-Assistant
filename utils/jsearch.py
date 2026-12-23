import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_URL = "https://jsearch.p.rapidapi.com/search-v2"

API_KEY = os.getenv("JSEARCH_API_KEY")

HEADERS = {
    "X-RapidAPI-Key": API_KEY or "",
    "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
}


def search_jsearch_jobs(query, city="", job_type="full-time"):

    if not API_KEY:
        raise ValueError("JSEARCH_API_KEY is missing from .env")

    search_query = query

    if city:
        search_query += f" jobs in {city}"

    params = {
        "query": search_query,
        "num_pages": "1",
        "country": "in",
        "date_posted": "all"
    }

    if job_type == "full-time":
        params["employment_types"] = "FULLTIME"

    elif job_type == "part-time":
        params["employment_types"] = "PARTTIME"

    elif job_type == "internship":
        params["employment_types"] = "INTERN"

    elif job_type == "work-from-home":
        params["work_from_home"] = "true"

    response = requests.get(
        API_URL,
        headers=HEADERS,
        params=params,
        timeout=(10, 60)
    )
    try:
        response.raise_for_status()
    except requests.exceptions.HTTPError as error:
        raise Exception(
            f"JSearch API error: {response.status_code} - {response.text}"
        ) from error

    result = response.json()

    data = result.get("data", {})

    if isinstance(data, dict):
        jobs = data.get("jobs", [])
    else:
        jobs = data if isinstance(data, list) else []

    formatted_jobs = []

    for job in jobs:

        formatted_jobs.append({
            "id": job.get("job_id"),
            "title": job.get("job_title", "Job Title"),
            "company": job.get("employer_name", "Not specified"),
            "city": ", ".join(
                filter(None, [
                    job.get("job_city"),
                    job.get("job_state"),
                    job.get("job_country")
                ])
            ) or "Not specified",
            "experience": job.get("job_required_experience") or "Not specified",
            "skills": job.get("job_required_skills") or "Not specified",
            "description": job.get("job_description", ""),
            "url": job.get("job_apply_link", ""),
            "type": job.get("job_employment_type", ""),
            "source": "JSearch"
        })

    return formatted_jobs
