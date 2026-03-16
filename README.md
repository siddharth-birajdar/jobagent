# 🤖 Job Application AI Agent

A multi-agent AI system built with [crewAI](https://github.com/joaomdmoura/crewAI) that automates tailoring your job application. Point it at your resume PDF and a job posting URL — it outputs a tailored resume, a personalized cover letter, and interview prep materials.

Drop extra documents into a `context/` folder (portfolio, project write-ups, bio, published work) and the agents will weave those specifics into the resume and cover letter automatically.

---

## ✨ What It Does

| Agent | Role |
|---|---|
| 🔍 **Job Researcher** | Scrapes and analyzes the job posting for required skills, tech stack, and culture signals |
| 👤 **Personal Profiler** | Reads your resume + GitHub + context docs to build a rich candidate profile |
| 📄 **Resume Strategist** | Rewrites your resume to match the role, drawing on all sources (no fabrication) |
| ✉️ **Cover Letter Writer** | Writes a personalized cover letter using specific examples from your context docs |
| 🎯 **Interview Preparer** | Generates targeted interview questions + STAR talking points |

**Output files** saved to `./output/`:
- `tailored_resume.md`
- `cover_letter.md`
- `interview_materials.md`

---

## 🚀 Quickstart

### 1. Clone & install

```bash
git clone https://github.com/YOUR_USERNAME/job-application-agent.git
cd job-application-agent
pip install -r requirements.txt
```

### 2. Set your API keys

```bash
cp .env.example .env
# Edit .env and fill in your keys, then:
source .env
```

### 3. Run it

```bash
# Minimal — from the folder where your resume lives
python main.py \
  --resume ./resume.pdf \
  --job-url "https://jobs.example.com/posting/123" \
  --about "Senior Python engineer with 6 years in ML and distributed systems."

# With GitHub + context folder for richer output
python main.py \
  --resume ./resume.pdf \
  --job-url "https://jobs.example.com/posting/123" \
  --github "https://github.com/yourname" \
  --about "Senior Python engineer with 6 years in ML." \
  --context-dir ./context
```

---

## 📂 The `context/` Folder

This is the key to richer, more specific output. Drop in any supporting documents and the agents will mine them for concrete examples, metrics, and stories to use in the resume and cover letter.

**What to put in it:**

| File | Examples |
|---|---|
| `.pdf` | Portfolio, published papers, project case studies, recommendation letters |
| `.txt` | Personal bio, project summaries, achievement list |
| `.docx` | Any Word docs — previous cover letters, performance reviews, writeups |

**Auto-detection:** if you have a `context/` folder next to your resume, it's picked up automatically — no flag needed.

```
my_applications/
├── resume.pdf
├── context/               ← auto-detected
│   ├── portfolio.pdf
│   ├── bio.txt
│   └── project_writeup.docx
└── output/                ← generated files land here
```

---

## 📁 Project Structure

```
job-application-agent/
├── main.py               # CLI entry point
├── crew.py               # Assembles agents + tasks into a Crew
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── agents/
│   ├── __init__.py
│   └── agent_factory.py  # All 5 agent definitions
│
├── tasks/
│   ├── __init__.py
│   └── task_factory.py   # All 5 task definitions
│
├── tools/
│   ├── __init__.py
│   └── tool_factory.py   # PDF/DOCX/TXT extraction + crewAI tool setup
│
└── output/               # Generated files (git-ignored)
    ├── tailored_resume.md
    ├── cover_letter.md
    └── interview_materials.md
```

---

## ⚙️ CLI Options

| Flag | Required | Description |
|---|---|---|
| `--resume` | ✅ | Path to your resume PDF |
| `--job-url` | ✅ | URL of the job posting |
| `--about` | ✅ | 2–5 sentence personal summary |
| `--github` | | Your GitHub profile URL |
| `--context-dir` | | Folder of supplementary docs (auto-detects `./context/`) |
| `--output-dir` | | Where to save outputs (default: `./output`) |
| `--model` | | OpenAI model (default: `gpt-4-turbo`) |

---

## 🔑 API Keys

| Key | Required | Where to get it |
|---|---|---|
| `OPENAI_API_KEY` | ✅ | [platform.openai.com](https://platform.openai.com) |
| `SERPER_API_KEY` | Optional | [serper.dev](https://serper.dev) — free tier available |

---

## 🚀 Publishing to GitHub

```bash
cd job-application-agent
git init
git add .
git commit -m "Initial commit: job application AI agent"
gh repo create job-application-agent --public --push --source=.
```

---