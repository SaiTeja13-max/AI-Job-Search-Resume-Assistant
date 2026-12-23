def extract_skills(resume_text):

    skills_list = [
        "Python",
        "Java",
        "C++",
        "SQL",
        "Machine Learning",
        "Deep Learning",
        "Artificial Intelligence",
        "Data Science",
        "Excel",
        "Power BI",
        "Tableau",
        "Pandas",
        "NumPy",
        "TensorFlow",
        "PyTorch",
        "HTML",
        "CSS",
        "JavaScript",
        "React",
        "Django",
        "Flask",
        "Git",
        "AWS"
    ]

    extracted_skills = []

    resume_text = resume_text.lower()

    for skill in skills_list:
        if skill.lower() in resume_text:
            extracted_skills.append(skill)

    return extracted_skills


def calculate_match(resume_skills, job_description):

    job_skills = extract_skills(job_description)

    if not job_skills:
        return 0, []

    matched_skills = []

    for skill in job_skills:
        if skill in resume_skills:
            matched_skills.append(skill)

    match_percentage = (len(matched_skills) / len(job_skills)) * 100

    missing_skills = [
        skill for skill in job_skills
        if skill not in resume_skills
    ]

    return round(match_percentage, 2), missing_skills

def generate_recommendations(missing_skills):

    recommendations = []

    for skill in missing_skills:
        recommendations.append(
            f"Improve your knowledge of {skill}."
        )

    if not recommendations:
        recommendations.append(
            "Your resume matches all identified job skills. Keep improving your practical experience."
        )

    return recommendations