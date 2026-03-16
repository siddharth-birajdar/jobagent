"""
tools/tool_factory.py

Builds and returns all crewAI tools needed by the agents.

Resume + context docs are merged into a single file so that only ONE
FileReadTool is registered. Gemini (and other strict LLM providers)
reject duplicate tool function names, so this avoids that error entirely.
"""

import os
import tempfile
from pathlib import Path


# ── Text extractors ───────────────────────────────────────────────────────────

def extract_text_from_pdf(pdf_path: str) -> str:
    try:
        from pypdf import PdfReader
    except ImportError:
        raise ImportError("Install pypdf:  pip install pypdf")
    reader = PdfReader(pdf_path)
    return "\n\n".join(page.extract_text() or "" for page in reader.pages).strip()


def extract_text_from_docx(docx_path: str) -> str:
    try:
        from docx import Document
    except ImportError:
        raise ImportError("Install python-docx:  pip install python-docx")
    doc = Document(docx_path)
    return "\n\n".join(p.text for p in doc.paragraphs if p.text.strip())


def extract_text_from_txt(txt_path: str) -> str:
    return Path(txt_path).read_text(encoding="utf-8", errors="replace").strip()


def extract_text(file_path: str) -> str:
    suffix = Path(file_path).suffix.lower()
    if suffix == ".pdf":
        return extract_text_from_pdf(file_path)
    elif suffix in (".docx", ".doc"):
        return extract_text_from_docx(file_path)
    elif suffix == ".txt":
        return extract_text_from_txt(file_path)
    else:
        print(f"  Skipping unsupported file type: {file_path}")
        return ""


# ── Temp-file helper ──────────────────────────────────────────────────────────

def to_temp_md(content: str, prefix: str = "doc_") -> str:
    tmp = tempfile.NamedTemporaryFile(
        mode="w", suffix=".md", delete=False, prefix=prefix, encoding="utf-8"
    )
    tmp.write(content)
    tmp.flush()
    return tmp.name


# ── Context folder loader ─────────────────────────────────────────────────────

def load_context_folder(context_dir: str) -> str:
    """
    Scan folder for .pdf, .txt, .docx — extract and return merged text.
    Returns empty string if folder missing or empty.
    """
    context_path = Path(context_dir)
    if not context_path.exists():
        print(f"  Context folder not found: {context_dir} -- skipping.")
        return ""

    supported = (".pdf", ".txt", ".docx", ".doc")
    files = sorted(
        f for f in context_path.iterdir()
        if f.is_file() and f.suffix.lower() in supported
    )

    if not files:
        print(f"  No supported files in context folder -- skipping.")
        return ""

    sections = []
    for f in files:
        print(f"  Loading context file: {f.name}")
        text = extract_text(str(f))
        if text:
            sections.append(f"## {f.stem}\n\n{text}")

    return "# Supplementary Context\n\n" + "\n\n---\n\n".join(sections) if sections else ""


# ── Main factory ──────────────────────────────────────────────────────────────

def build_tools(resume_path: str, context_dir: str | None = None) -> dict:
    """
    Build and return all tools as a dict.

    Resume + context are merged into ONE temp file so only a single
    FileReadTool is created. This prevents Gemini's duplicate function
    declaration error.

    Returns dict with keys:
      scrape_tool, search_tool, read_candidate, has_context
    """
    from crewai_tools import ScrapeWebsiteTool, FileReadTool, SerperDevTool

    # Resume
    resume_text = extract_text(resume_path)
    print(f"  Resume extracted ({len(resume_text)} chars)")

    # Context folder — auto-detect ./context/ next to resume if not specified
    if context_dir is None:
        context_dir = str(Path(resume_path).parent / "context")
    context_text = load_context_folder(context_dir)

    # Merge into one combined candidate file
    combined = f"# Resume\n\n{resume_text}"
    if context_text:
        combined += f"\n\n---\n\n{context_text}"
        print(f"  Context merged into candidate profile.")

    combined_path = to_temp_md(combined, prefix="candidate_")
    print(f"  Candidate profile ready -> {combined_path}")

    tools: dict = {
        "scrape_tool": ScrapeWebsiteTool(),
        "read_candidate": FileReadTool(file_path=combined_path),
        "has_context": bool(context_text),
        "search_tool": SerperDevTool() if os.environ.get("SERPER_API_KEY") else None,
    }

    return tools