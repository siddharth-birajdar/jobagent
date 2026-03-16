"""
agents/agent_factory.py

Defines all five crewAI agents used in the job application pipeline.

Context tools (read_context, semantic_search_context) are available when
the user provides a ./context/ folder with supplementary docs like
portfolios, project write-ups, bios, or recommendation letters.
These are given to the profiler, resume strategist, and cover letter
writer — the three agents that benefit most from rich candidate material.
"""

from crewai import Agent
from crewai import LLM

# # Local Mistral via Ollama using crewAI's built-in LLM class
# local_llm = LLM(
#     model="ollama/mistral",
#     base_url="http://localhost:11434",
# )

import os
os.environ["GOOGLE_API_KEY"] = "your_api_key"
local_llm = LLM(
    model = "gemini-2.5-flash"
    ,temperature=1
    )

 
 
def build_agents(tools: dict) -> dict:
    web_tools = [t for t in [
        tools.get("scrape_tool"),
        tools.get("search_tool"),
    ] if t]
 
    # All agents that need candidate info share the same single tool
    candidate_tools = [t for t in [
        tools.get("scrape_tool"),
        tools.get("search_tool"),
        tools.get("read_candidate"),
    ] if t]
 
    has_context = tools.get("has_context", False)
    context_note = (
        " Supplementary context documents (portfolio, project write-ups, bio, etc.) "
        "are included in the candidate file — use them for specific examples and metrics."
        if has_context else ""
    )
 
    researcher = Agent(
        llm=local_llm,
        role="Tech Job Researcher",
        goal="Analyze the provided job description to identify required skills, "
             "qualifications, tech stack, and culture signals.",
        tools=web_tools,
        verbose=True,
        backstory=(
            "You are an expert at dissecting job descriptions to extract exactly "
            "what employers are looking for — required vs nice-to-have skills, "
            "culture signals, and hidden priorities between the lines."
        ),
    )
 
    profiler = Agent(
        llm=local_llm,
        role="Personal Profiler for Engineers",
        goal="Build a rich profile of the candidate from their resume, GitHub, "
             "personal write-up, and any supplementary documents." + context_note,
        tools=candidate_tools,
        verbose=True,
        backstory=(
            "You synthesize information from multiple sources to build comprehensive "
            "candidate profiles, uncovering not just what someone has done but what "
            "makes them uniquely valuable to an employer."
        ),
    )
 
    resume_strategist = Agent(
        llm=local_llm,
        role="Resume Strategist for Engineers",
        goal="Rewrite the candidate's resume to best match the job requirements "
             "without fabricating anything." + context_note,
        tools=candidate_tools,
        verbose=True,
        backstory=(
            "You reframe real experience in the language of the job posting, "
            "surfacing the most relevant achievements and quantifying impact "
            "wherever the source material supports it."
        ),
    )
 
    cover_letter_writer = Agent(
        llm=local_llm,
        role="Cover Letter Writer",
        goal="Write a compelling, specific cover letter connecting the candidate's "
             "background to this exact role." + context_note,
        tools=candidate_tools,
        verbose=True,
        backstory=(
            "You write cover letters that tell a story — mining portfolios, project "
            "docs, and resumes for the one specific detail that makes a hiring manager "
            "stop and pick up the phone."
        ),
    )
 
    interview_preparer = Agent(
        llm=local_llm,
        role="Engineering Interview Preparer",
        goal="Generate targeted interview questions and STAR-method talking points "
             "based on the tailored resume and job requirements.",
        tools=candidate_tools,
        verbose=True,
        backstory=(
            "You anticipate what interviewers will ask and help candidates prepare "
            "confident, specific answers grounded in their real experience."
        ),
    )
 
    return {
        "researcher": researcher,
        "profiler": profiler,
        "resume_strategist": resume_strategist,
        "cover_letter_writer": cover_letter_writer,
        "interview_preparer": interview_preparer,
    }
 