"""
crew.py

Assembles the full crewAI Crew from agents and tasks.
This is the single wiring point — main.py only calls build_crew().
"""

from crewai import Crew

from agents import build_agents
from tasks import build_tasks
from tools import build_tools


def build_crew(inputs: dict) -> Crew:
    """
    Build the full job application Crew.

    Args:
        inputs: dict containing at minimum:
            - resume_path     (str)  path to resume PDF
            - job_posting_url (str)
            - github_url      (str)
            - personal_writeup(str)
            - output_dir      (str)
            - context_dir     (str | None)  path to supplementary docs folder

    Returns:
        A configured crewAI Crew ready to kickoff()
    """
    resume_path = inputs["resume_path"]
    context_dir = inputs.get("context_dir")   # may be None

    print("Building tools...")
    tools = build_tools(resume_path, context_dir=context_dir)

    inputs["has_context"] = tools.get("has_context", False)

    print("Building agents...")
    agents = build_agents(tools)

    print("Building tasks...")
    tasks = build_tasks(agents, inputs)

    crew = Crew(
        agents=list(agents.values()),
        tasks=list(tasks.values()),
        verbose=True,
    )

    return crew