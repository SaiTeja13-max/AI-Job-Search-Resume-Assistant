from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()


def recommend_careers(resume_text):

    llm = ChatOpenAI(
        model="gpt-6-luna"
    )

    prompt = f"""
    Analyse the following resume and recommend
    the 5 most suitable career paths.

    For each career path, provide:
    1. Career title
    2. Why it suits the candidate
    3. Required skills
    4. Skills the candidate should improve

    Keep the recommendations suitable for freshers
    and entry-level candidates.

    Resume:
    {resume_text}
    """

    response = llm.invoke(prompt)

    return response.content