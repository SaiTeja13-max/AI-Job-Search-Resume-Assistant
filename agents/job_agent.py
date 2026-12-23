import os
from typing import TypedDict

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, START, END

load_dotenv()


# Define agent state
class ResumeState(TypedDict):
    resume_text: str
    job_description: str
    analysis: str


# Initialize AI model
llm = ChatOpenAI(
    model="gpt-6-luna",
    api_key=os.getenv("OPENAI_API_KEY")
)


# Node 1: Analyze Resume
def analyze_resume_node(state: ResumeState):

    messages = [
        SystemMessage(
            content="""
            You are an expert AI Resume Analyzer and Career Advisor.

            Analyze the candidate's resume against the job description.

            Identify:
            1. Candidate strengths
            2. Relevant technical skills
            3. Missing skills
            4. Experience gaps
            5. Resume improvement suggestions
            6. Interview preparation tips

            Give clear and practical recommendations.
            """
        ),

        HumanMessage(
            content=f"""
            RESUME:
            {state['resume_text']}

            JOB DESCRIPTION:
            {state['job_description']}
            """
        )
    ]

    response = llm.invoke(messages)

    return {"analysis": response.content}


# Node 2: Generate Final Report
def generate_report_node(state: ResumeState):

    report = state["analysis"]

    return {"analysis": report}


# Build LangGraph workflow
workflow = StateGraph(ResumeState)

workflow.add_node("analyze_resume", analyze_resume_node)
workflow.add_node("generate_report", generate_report_node)

workflow.add_edge(START, "analyze_resume")
workflow.add_edge("analyze_resume", "generate_report")
workflow.add_edge("generate_report", END)

# Compile agent
resume_agent = workflow.compile()


# Main function
def analyze_resume(resume_text, job_description):

    if not os.getenv("OPENAI_API_KEY"):
        return "Error: OpenAI API key not found."

    result = resume_agent.invoke({
        "resume_text": resume_text,
        "job_description": job_description,
        "analysis": ""
    })

    return result["analysis"]