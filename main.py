#!/usr/bin/env python3
"""
Job Application AI Agent — CLI Entry Point

Usage:
    python main.py --resume ./my_resume.pdf --job-url https://... --about "I am a..."

    # With supplementary context docs (portfolio, bio, project write-ups, etc.)
    python main.py --resume ./my_resume.pdf --job-url https://... --about "..." \\
                   --context-dir ./context
"""
import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="langchain_community")
import argparse
import os
import sys
from pathlib import Path

from crew import build_crew


def parse_args():
    parser = argparse.ArgumentParser(
        description="AI Job Application Agent — tailors your resume, writes your cover letter",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage (auto-detects ./context/ folder if it exists)
  python main.py \\
    --resume ./resume.pdf \\
    --job-url "https://jobs.example.com/posting/123" \\
    --about "Senior Python engineer with 6 years in ML."

  # Explicit context folder
  python main.py \\
    --resume ./resume.pdf \\
    --job-url "https://jobs.example.com/posting/123" \\
    --about "Senior Python engineer with 6 years in ML." \\
    --context-dir ./my_context_docs

Context folder can contain any mix of:
  .pdf   — portfolio, published papers, project docs
  .txt   — bio, personal statement, project summaries
  .docx  — any Word documents
        """
    )
    parser.add_argument(
        "--resume", default="./Siddharth_Birajdar_Master_Resume.pdf",
        help="Path to your resume PDF (e.g. ./resume.pdf)"
    )
    parser.add_argument(
        "--job-url", required=True,
        help="URL of the job posting to apply for"
    )
    parser.add_argument(
        "--github", default="",
        help="Your GitHub profile URL (optional but recommended)"
    )
    parser.add_argument(
        "--about", default="",
        help="Short personal write-up (2-5 sentences about yourself)"
    )
    parser.add_argument(
        "--context-dir", default=None,
        help=(
            "Folder of supplementary docs to enrich the resume & cover letter "
            "(supports .pdf, .txt, .docx). "
            "Defaults to ./context/ next to your resume if it exists."
        )
    )
    parser.add_argument(
        "--output-dir", default="./output",
        help="Directory to save output files (default: ./output)"
    )
    return parser.parse_args()


def validate_inputs(args):
    resume_path = Path(args.resume)
    if not resume_path.exists():
        print(f"Resume file not found: {args.resume}")
        sys.exit(1)
    if resume_path.suffix.lower() != ".pdf":
        print(f"Resume must be a PDF file, got: {resume_path.suffix}")
        sys.exit(1)

    if args.context_dir and not Path(args.context_dir).exists():
        print(f"Context folder not found: {args.context_dir}")
        sys.exit(1)

    if not os.environ.get("SERPER_API_KEY"):
        print("SERPER_API_KEY not set — web search will be disabled.")


def main():
    args = parse_args()
    validate_inputs(args)

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Resolve context dir: use explicit flag, else auto-detect ./context/
    context_dir = args.context_dir
    if context_dir is None:
        default_ctx = Path(args.resume).parent / "context"
        if default_ctx.exists():
            context_dir = str(default_ctx)

    print("\n🚀 Starting Job Application AI Agent...")
    print(f"   Resume:      {args.resume}")
    print(f"   Job URL:     {args.job_url}")
    print(f"   GitHub:      {args.github or '(not provided)'}")
    print(f"   Context dir: {context_dir or '(none)'}")
    print(f"   Output:      {output_dir}/\n")

    inputs = {
        "job_posting_url": args.job_url,
        "github_url": args.github,
        "personal_writeup": args.about,
        "resume_path": str(Path(args.resume).resolve()),
        "context_dir": context_dir,
        "output_dir": str(output_dir.resolve()),
    }

    crew = build_crew(inputs)
    crew.kickoff(inputs=inputs)

    print("\nDone! Output files saved to:", output_dir)
    print("   tailored_resume.md")
    print("   cover_letter.md")
    print("   interview_materials.md")


if __name__ == "__main__":
    main()