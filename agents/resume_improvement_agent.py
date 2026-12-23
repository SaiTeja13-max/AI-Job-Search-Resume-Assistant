from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()


def improve_resume(resume_text):

    llm = ChatOpenAI(
        model="gpt-6-luna"
    )

    prompt = f"""
    Analyse the following resume in detail.

    Provide the following:

    1. Resume Strengths
    2. Resume Weaknesses
    3. Missing Resume Sections
    4. Skills the Candidate Should Learn
    5. ATS Compatibility Improvements
    6. Suggestions to Improve Project Descriptions
    7. Overall Resume Improvement Tips

    Give practical suggestions suitable for freshers
    and entry-level candidates.

    Be honest and specific. Do not invent experience
    or qualifications.

    Resume:
    {resume_text}
    """

    response = llm.invoke(prompt)

    return response.content