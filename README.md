# 💡 IdeaSpark — Agentic AI Mini Project Idea Generator

> **AI Agent System · Semester IV ECE · B.Tech ECE-A · 2025–26**

A production-grade **agentic AI system** that takes a domain of interest and skill level as input, autonomously researches trending projects and best practices via live web search, generates 5 unique project ideas with descriptions, required skills, and first steps — then evaluates the entire set using an **LLM-as-Judge** for originality, doability, and learning value.

**Live Demo →** _[Add Streamlit/Railway URL here after deployment]_

---

## 👥 Team

| Role | Member | Roll No. |
|---|---|---|
| **Role A — Architect & Integrator** | Ayush Motghare | _[Roll No.]_ |
| **Role B — Builder & Deployer** | Tejas Gote | _[Roll No.]_ |

**Semester:** IV · B.Tech ECE-A
**Department:** Electronics and Communication Engineering
**Date:** 22/04/2026

---

## 📋 Table of Contents

1. [Problem Statement](#-problem-statement)
2. [Why an Agentic Approach](#-why-an-agentic-approach)
3. [System Architecture](#-system-architecture)
4. [Agent Workflow](#-agent-workflow)
5. [Task Decomposition](#-task-decomposition)
6. [LLM-as-Judge](#-llm-as-judge)
7. [Technology Stack](#-technology-stack)
8. [Key Features](#-key-features)
9. [Setup & Installation](#-setup--installation)
10. [Deployment](#-deployment)
11. [Example Output](#-example-output)
12. [Demo Video](#-demo-video)
13. [Project Structure](#-project-structure)

---

## 🎯 Problem Statement

### The "Blank Page" Problem — Students Stuck Before They Start

One of the biggest challenges for engineering and computer science students is not building a project — it is **deciding what to build**. Students who want to learn IoT, web development, machine learning, or any other domain face a frustrating paradox: they need to build projects to learn, but they don't know enough yet to come up with good project ideas.

The typical student experience:
- Searches Google for "IoT project ideas" → gets the same 10 tutorials from 2019
- Finds ideas that are either too simple (LED blink) or too complex (autonomous drone)
- Has no sense of what skills are required or where to even begin
- Spends hours researching before writing a single line of code

What they actually need is:
> *"Give me 5 real, interesting IoT project ideas for a beginner that I can actually build, with the skills I need and the first steps to get started."*

### Why Existing Tools Fail

A standard search engine or chatbot cannot solve this because:

- ❌ **No live trend awareness** — suggestions are generic and outdated, not based on what is actually popular in 2025–26
- ❌ **No skill-level calibration** — the same ideas are shown to beginners and advanced students
- ❌ **No structured output** — a list of names is not actionable; students still don't know where to start
- ❌ **No quality evaluation** — there is no way to know if the ideas are good, original, or actually learnable

### User, Need, and Goal

| | |
|---|---|
| **User** | Engineering and CS students (Beginner to Advanced) looking to start a personal, academic, or portfolio project |
| **Need** | Structured, skill-appropriate, research-backed project ideas with clear first steps — tailored to their domain and level |
| **Goal** | An agentic system that researches current trends, generates 5 unique project ideas with descriptions, required skills, and first steps, and evaluates them for originality, doability, and learning value |

---

## 🤖 Why an Agentic Approach

| Requirement | Why a Single Prompt Fails | Why the Agent Works |
|---|---|---|
| Current trending projects | LLM training data is months old — suggestions are stale | Trend Researcher calls Tavily at query time for live data |
| Skill-level calibration | Generic prompts produce one-size-fits-all output | Agent receives level as a parameter and filters accordingly |
| Structured JSON output | Free-form text is unusable for card rendering | Idea Generator is prompted strictly for JSON with defined fields |
| Quality assurance | No way to verify if ideas are good | LLM-as-Judge independently scores originality, doability, learning |
| Multi-step coordination | Research + generation + evaluation can't be one prompt | Each stage is discrete, verifiable, and independently improvable |

The key agentic property is **specialised role separation**: the Trend Researcher, Idea Generator, and Judge are three independent agents each doing one job well — not a single monolithic prompt trying to do everything.

---

## 🏗 System Architecture

```
┌──────────────────────────────────────────────────┐
│                  Streamlit UI                     │
│    Domain · Skill Level · Specific Interest       │
└─────────────────────┬────────────────────────────┘
                      │
                      ▼
┌──────────────────────────────────────────────────┐
│            Trend Researcher Agent                 │
│   Runs 3 targeted Tavily searches:                │
│   · Trending projects in domain (2025–26)         │
│   · Best projects for skill level                 │
│   · Popular open source projects on GitHub        │
└──────────────────────┬────────────────────────────┘
                       │
              ┌────────┴────────────────┐
              │    Tavily Search API    │
              │    (3 live searches)    │
              └────────┬────────────────┘
                       │ Research summary (markdown)
                       ▼
┌──────────────────────────────────────────────────┐
│            Idea Generator Agent                   │
│   Receives: domain + level + custom + trends      │
│   Outputs: 5 ideas as structured JSON             │
│   Each idea: title, description, skills,          │
│              first_steps                          │
└─────────────────────┬────────────────────────────┘
                      │
                      ▼
┌──────────────────────────────────────────────────┐
│         LLM-as-Judge (Evaluator Agent)            │
│   Scores the full set of 5 ideas:                 │
│   Originality · Doability · Learning Value        │
│   Overall Score (0–10) + Feedback                 │
└─────────────────────┬────────────────────────────┘
                      │
                      ▼
┌──────────────────────────────────────────────────┐
│         Final Output — Streamlit UI               │
│   5 idea cards + Score panel + Judge feedback     │
└──────────────────────────────────────────────────┘
```

---

## 🔄 Agent Workflow

### Step 1 — User Input
User selects a domain (e.g. IoT, Web Dev, ML), a skill level (Beginner / Intermediate / Advanced), and optionally enters a specific interest (e.g. "healthcare", "smart home").

### Step 2 — Trend Researcher Agent
Runs **3 targeted Tavily searches** to gather live, current data:
1. `trending [domain] projects 2025 2026`
2. `best [level] [domain] project ideas for students`
3. `popular [domain] open source beginner projects github`

Results are filtered (min. 80 characters, no duplicate URLs) and formatted into a markdown research summary.

### Step 3 — Idea Generator Agent
Gemini receives the domain, level, custom interest, and research summary. It is prompted to respond with a strict JSON array of 5 ideas. Each idea contains:
- **Title** — short, punchy project name
- **Description** — 2–3 sentences on what it does and why it matters
- **Skills** — specific technologies required (e.g. "Python Flask", "Arduino", "React")
- **First Steps** — 3 concrete, actionable starting points

### Step 4 — LLM-as-Judge Evaluation
A **separate Gemini call** (the Judge) receives all 5 ideas and scores the set collectively. It has no memory of generating the ideas — it evaluates them as an independent expert mentor would.

### Step 5 — Final Output
Streamlit renders 5 colour-coded idea cards alongside the judge's score panel with per-criterion breakdown and improvement feedback.

---

## 📊 Task Decomposition

| Stage | Agent | Input | Tool Used | Output | Decision Logic |
|---|---|---|---|---|---|
| **1. User input** | — | Domain + Level + Custom interest | Streamlit UI | Input parameters | Always executes |
| **2. Trend research** | Trend Researcher | Domain + Level + Custom | Tavily Search API (3 calls) | Filtered markdown research summary | Always executes — 3 fixed queries |
| **3. Idea generation** | Idea Generator | Domain + Level + Research summary | Gemini API | JSON array of 5 ideas | Always executes; JSON parsed and validated |
| **4. Judge evaluation** | LLM-as-Judge | 5 ideas + Domain + Level | Gemini API (separate call) | Score per criterion + overall + feedback | Always executes independently |
| **5. Display** | — | Ideas list + Judgment dict | Streamlit UI | 5 idea cards + score panel | Always renders; error card shown if generation fails |

### Idea Validation Logic
```
Gemini returns JSON
      │
      ▼
Is it valid JSON array?
   YES → Parse and validate each idea has required fields
   NO  → Strip markdown fences and retry parse
         Still fails → Show error card to user
      │
      ▼
Does each idea have title, description, skills, first_steps?
   YES → Render idea card
   NO  → Fill missing fields with fallback values
```

---

## ⚖️ LLM-as-Judge

The Judge is a **completely separate Gemini call** that evaluates the full set of 5 ideas collectively — not individually. It acts as an expert mentor reviewing whether the batch of ideas is genuinely useful for the student.

### Scoring Criteria

| Criterion | What It Checks | Score Interpretation |
|---|---|---|
| **Originality (0–10)** | Are the ideas creative and non-obvious? Do they go beyond basic tutorials? | 8–10: Genuinely fresh; 5–7: Some overlap with common ideas; <5: Generic tutorial list |
| **Doability (0–10)** | Can a student at the stated level realistically build these? | 8–10: Clearly achievable; 5–7: Some may be too complex; <5: Unrealistic for level |
| **Learning Value (0–10)** | Will building these ideas genuinely grow the student's skills? | 8–10: High skill growth; 5–7: Moderate; <5: Little new learning |

### Judge Output Format
```
ORIGINALITY: <score>
DOABILITY:   <score>
LEARNING:    <score>
OVERALL:     <score>
FEEDBACK:    <one or two sentences on the most important improvement>
```

---

## 🛠 Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| **UI** | Streamlit | Domain/level input, step tracker, idea cards, score panel |
| **LLM** | Google Gemini API (`google-genai`) | Idea generation and Judge evaluation |
| **Search Tool** | Tavily Search API | Live web research — trending projects, best practices, GitHub |
| **Language** | Python 3.11+ | All backend logic and agent orchestration |
| **Environment** | python-dotenv | Secure API key loading from `.env` |
| **Deployment** | Streamlit Cloud → Railway | Cloud hosting with public live URL |

---

## ✨ Key Features

- **Live trend research** — Tavily searches what is actually popular in 2025–26, not stale training data
- **Skill-level calibration** — Beginner, Intermediate, and Advanced ideas are meaningfully different
- **Structured JSON output** — each idea rendered as a clean card with title, description, skills, and first steps
- **LLM-as-Judge quality gate** — independent evaluation scores the full set before displaying
- **Domain + custom interest** — works for any technical domain with optional focus area
- **Colour-coded idea cards** — 5 visually distinct cards with animated reveal
- **Animated step tracker** — shows Research → Generate → Evaluate progress in real time

---

## 🚀 Setup & Installation

### Prerequisites
- Python 3.11 or higher
- A [Google Gemini API key](https://aistudio.google.com)
- A [Tavily API key](https://app.tavily.com)

### 1. Clone the repository
```bash
git clone https://github.com/your-username/ideaspark.git
cd ideaspark
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Create your `.env` file
```env
GEMINI_API_KEY=your_gemini_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

> ⚠️ Never commit `.env` to GitHub. It is already listed in `.gitignore`.

### 4. Run the app
```bash
streamlit run app.py
```

Open your browser at `http://localhost:8501`

---

## 🌐 Deployment

### Step 1 — Deploy on Streamlit Community Cloud
1. Push your repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io) → New app
3. Select your repo and `app.py`
4. Add secrets: `GEMINI_API_KEY` and `TAVILY_API_KEY` in the Secrets tab
5. Click Deploy — you get a public `.streamlit.app` URL

### Step 2 — Link to Railway
1. Go to [railway.app](https://railway.app) → New Project → Deploy from GitHub
2. Select your repository
3. Add environment variables: `GEMINI_API_KEY` and `TAVILY_API_KEY`
4. Railway uses the `Procfile` automatically

`Procfile`:
```
web: streamlit run app.py --server.port=$PORT --server.address=0.0.0.0
```

### Common Errors

| Error | Fix |
|---|---|
| `KeyError: GEMINI_API_KEY` | Add key to Railway Variables tab or Streamlit Secrets |
| `429 RESOURCE_EXHAUSTED` | Gemini free tier hit — wait 24 hrs or create a new API key |
| `JSONDecodeError` in idea_agent | Gemini returned malformed JSON — regenerate once |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` again |

---

## 📄 Example Output

**Input:**
```
Domain:   IoT (Internet of Things)
Level:    Beginner
Interest: smart home
```

**Generated Ideas (sample):**

| # | Title | Skills | First Step |
|---|---|---|---|
| 1 | Smart Plant Watering System | Arduino, Soil Sensor, Python | Buy a soil moisture sensor module |
| 2 | Home Temperature Dashboard | Raspberry Pi, DHT22, Flask | Set up Raspberry Pi with Raspbian OS |
| 3 | Motion-Triggered Security Light | ESP8266, PIR Sensor, MQTT | Install Arduino IDE and ESP8266 board |
| 4 | Voice-Controlled Fan Speed | Python, Google Speech API, PWM | Install SpeechRecognition library |
| 5 | Smart Energy Monitor | ACS712, NodeMCU, ThingSpeak | Connect ACS712 sensor to NodeMCU |

**Judge Score:** `8.2 / 10`
**Feedback:** *Ideas are practical and well-calibrated for beginners; adding one idea involving cloud integration would increase learning value.*

---

## 🎥 Demo Video

> 📹 **Loom walkthrough:** _[Link to be added]_

The video covers:
- Problem statement and motivation
- Architecture walkthrough
- Live code explanation
- End-to-end demo with a real domain input
- LLM-as-Judge evaluation in action

---

## 🗂 Project Structure

```
ideaspark/
├── app.py              # Streamlit UI + agent orchestration
├── research_agent.py   # Tavily trend research (3 live searches)
├── idea_agent.py       # Gemini idea generation → structured JSON
├── judge_agent.py      # LLM-as-Judge evaluation logic
├── requirements.txt    # Python dependencies
├── Procfile            # Railway deployment config
├── .env.template       # Environment variable template
├── .gitignore          # Excludes .env from version control
└── README.md           # This file
```

---

## 📦 Requirements

```
streamlit>=1.40.0
google-genai>=1.0.0
tavily-python>=0.3.3
python-dotenv>=1.0.0
```

---

## 🔒 Environment Variables

| Variable | Description | Where to Get |
|---|---|---|
| `GEMINI_API_KEY` | Google Gemini API key | [aistudio.google.com](https://aistudio.google.com) |
| `TAVILY_API_KEY` | Tavily Search API key | [app.tavily.com](https://app.tavily.com) |

---

*IdeaSpark · ECE Semester IV Project · B.Tech ECE-A · 2025–26*
