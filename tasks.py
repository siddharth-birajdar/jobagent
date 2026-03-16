"""
tasks/task_factory.py

Defines all crewAI tasks for the job application pipeline.

The profile_task and cover_letter_task explicitly instruct agents to
draw on supplementary context documents (portfolio, project write-ups,
bios, etc.) when available, in addition to the resume.
"""

import os
from crewai import Task


def build_tasks(agents: dict, inputs: dict) -> dict:
    """
    Build and return all tasks wired to the appropriate agents.

    Args:
        agents: dict from build_agents()
        inputs: runtime inputs dict (used to resolve output paths
                and to inject context availability into task prompts)

    Returns:
        Ordered dict of task objects
    """
    output_dir = inputs.get("output_dir", "./output")
    has_context = inputs.get("has_context", False)

    context_instruction = (
        " Also consult the supplementary context documents provided "
        "(portfolio pieces, project write-ups, bio, etc.) — these contain "
        "specific stories, metrics, and achievements that should be woven in."
        if has_context else ""
    )

    # ── 1. Research the job posting ──────────────────────────────────────
    research_task = Task(
        description=(
            "Analyze the job posting at {job_posting_url}. "
            "Scrape the page and extract: required skills, nice-to-have skills, "
            "years of experience, tech stack, team/culture hints, and any "
            "explicit values or mission statements mentioned."
        ),
        expected_output=(
            "A structured breakdown of: required skills, preferred skills, "
            "experience level, tech stack, and company culture signals."
        ),
        agent=agents["researcher"],
        async_execution=True,
    )

    # ── 2. Profile the candidate ──────────────────────────────────────────
    profile_task = Task(
        description=(
            "Build a comprehensive profile of the candidate using: "
            "their GitHub profile ({github_url}), personal write-up ({personal_writeup}), "
            "and their resume."
            + context_instruction +
            " Extract: technical skills, notable projects with measurable outcomes, "
            "work history highlights, soft skills, and unique differentiators."
        ),
        expected_output=(
            "A detailed candidate profile covering: technical skills, notable projects "
            "(with specific results/metrics where available), work history highlights, "
            "soft skills, and unique differentiators that set this candidate apart."
        ),
        agent=agents["profiler"],
        async_execution=True,
    )

    # ── 3. Tailor the resume ──────────────────────────────────────────────
    resume_strategy_task = Task(
        description=(
            "Using the job requirements and candidate profile from previous tasks, "
            "rewrite the candidate's resume to best match the role."
            + context_instruction +
            " Update the summary, work experience bullets, skills section, and education. "
            "Do NOT invent information — only reframe and emphasize what is real. "
            "Quantify achievements wherever the source material supports it. "
            "Output clean Markdown."
        ),
        expected_output=(
            "A complete, tailored resume in Markdown format that highlights the "
            "candidate's most relevant qualifications, with specific achievements "
            "and metrics drawn from all available sources."
        ),
        output_file=os.path.join(output_dir, "tailored_resume.md"),
        context=[research_task, profile_task],
        agent=agents["resume_strategist"],
    )

    # ── 4. Write cover letter ─────────────────────────────────────────────
    cover_letter_task = Task(
        description=(
            "Write a professional, personalized cover letter for the job at {job_posting_url}. "
            "Use the tailored resume, candidate profile, and job requirements."
            + context_instruction +
            " Structure: "
            "1) Compelling opening hook that references something specific about the company, "
            "2) 2-3 paragraphs connecting specific candidate experiences/projects to the role's needs "
            "   — use concrete examples, not generic claims, "
            "3) Genuine enthusiasm for the company's mission or product, "
            "4) Clear call to action close. "
            "Tone: confident but not arrogant. Length: 3-4 paragraphs. "
            "Output clean Markdown."
        ),
        expected_output=(
            "A polished, tailored cover letter in Markdown (3-4 paragraphs) with "
            "specific examples and stories that a hiring manager would find compelling."
        ),
        output_file=os.path.join(output_dir, "cover_letter.md"),
        context=[research_task, profile_task, resume_strategy_task],
        agent=agents["cover_letter_writer"],
    )

    # ── 5. Interview prep ─────────────────────────────────────────────────
    interview_preparation_task = Task(
        description=(
            "Create targeted interview preparation materials based on the tailored "
            "resume and job requirements. Include: "
            "1) 8-10 likely technical questions with suggested answer frameworks, "
            "2) 5 behavioral questions with STAR-method talking points tied to "
            "   specific experiences from the resume, "
            "3) 3 smart questions the candidate should ask the interviewer. "
            "Output clean Markdown."
        ),
        expected_output=(
            "A structured interview prep document with technical questions, "
            "behavioral questions with STAR talking points, and smart questions to ask."
        ),
        output_file=os.path.join(output_dir, "interview_materials.md"),
        context=[research_task, profile_task, resume_strategy_task],
        agent=agents["interview_preparer"],
    )

    return {
        "research_task": research_task,
        "profile_task": profile_task,
        "resume_strategy_task": resume_strategy_task,
        "cover_letter_task": cover_letter_task,
        "interview_preparation_task": interview_preparation_task,
    }