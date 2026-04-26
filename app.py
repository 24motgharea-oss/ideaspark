import os
from dotenv import load_dotenv
load_dotenv()

import streamlit as st
from research_agent import run_trend_research
from idea_agent import generate_ideas
from judge_agent import evaluate_ideas

st.set_page_config(
    page_title="IdeaSpark — AI Project Idea Generator",
    page_icon="💡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:wght@400;600;700;900&family=Cabinet+Grotesk:wght@300;400;500;700&family=DM+Mono:wght@300;400&display=swap');

:root {
    --bg:      #0a0a08;
    --bg2:     #111110;
    --bg3:     #1a1a17;
    --border:  #2a2a24;
    --gold:    #e8b84b;
    --lime:    #b8e04a;
    --coral:   #e86b4a;
    --text:    #e8e4d8;
    --muted:   #6a6a5a;
    --faint:   #1e1e1a;
}

html, body, [class*="css"] {
    font-family: 'Cabinet Grotesk', sans-serif !important;
    background: var(--bg) !important;
    color: var(--text) !important;
}
.stApp { background: var(--bg) !important; }

/* noise texture overlay */
.stApp::after {
    content: '';
    position: fixed; inset: 0;
    background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)' opacity='0.04'/%3E%3C/svg%3E");
    pointer-events: none;
    z-index: 999;
    opacity: 0.4;
}

/* ── Header ── */
.spark-header {
    padding: 3rem 0 2rem;
    text-align: center;
}
.spark-tag {
    font-family: 'DM Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.28em;
    color: var(--gold);
    text-transform: uppercase;
    margin-bottom: 0.8rem;
    opacity: 0;
    animation: popIn 0.5s ease 0.1s forwards;
}
.spark-title {
    font-family: 'Fraunces', serif !important;
    font-size: 4rem;
    font-weight: 900;
    color: var(--text);
    line-height: 1;
    margin: 0;
    opacity: 0;
    animation: popIn 0.6s ease 0.2s forwards;
}
.spark-title em {
    font-style: italic;
    color: var(--gold);
}
.spark-sub {
    font-size: 0.9rem;
    font-weight: 300;
    color: var(--muted);
    margin-top: 0.8rem;
    letter-spacing: 0.03em;
    opacity: 0;
    animation: popIn 0.6s ease 0.35s forwards;
}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: var(--bg2) !important;
    border-right: 1px solid var(--border) !important;
}
section[data-testid="stSidebar"] * { color: var(--text) !important; }

section[data-testid="stSidebar"] .stSelectbox [data-baseweb="select"] > div,
section[data-testid="stSidebar"] .stTextInput input {
    background: var(--bg) !important;
    border: 1px solid var(--border) !important;
    border-radius: 6px !important;
    color: var(--text) !important;
    font-family: 'Cabinet Grotesk', sans-serif !important;
    font-size: 0.88rem !important;
}
section[data-testid="stSidebar"] .stTextInput input:focus {
    border-color: var(--gold) !important;
    box-shadow: 0 0 0 3px rgba(232,184,75,0.12) !important;
}

/* ── Button ── */
.stButton > button[kind="primary"] {
    background: var(--gold) !important;
    color: #0a0a08 !important;
    font-family: 'Fraunces', serif !important;
    font-size: 0.95rem !important;
    font-weight: 700 !important;
    border: none !important;
    border-radius: 6px !important;
    padding: 0.65rem 1.2rem !important;
    width: 100% !important;
    transition: all 0.2s ease !important;
    letter-spacing: 0.01em !important;
}
.stButton > button[kind="primary"]:hover {
    background: #f0c660 !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 24px rgba(232,184,75,0.3) !important;
}

/* ── Step tracker ── */
.steps-row {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0;
    margin: 2rem 0 1.5rem;
}
.snode { display: flex; flex-direction: column; align-items: center; gap: 5px; }
.scircle {
    width: 34px; height: 34px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-family: 'DM Mono', monospace; font-size: 0.72rem;
    transition: all 0.4s ease;
}
.scircle.done { background: var(--gold); color: #0a0a08; font-weight: 700; box-shadow: 0 0 14px rgba(232,184,75,0.45); }
.scircle.active { background: transparent; border: 1.5px solid var(--gold); color: var(--gold); animation: glowPulse 1.8s infinite; }
.scircle.idle { background: var(--bg3); border: 1px solid var(--border); color: var(--muted); }
.slabel { font-family: 'DM Mono', monospace; font-size: 0.58rem; letter-spacing: 0.1em; text-transform: uppercase; color: var(--muted); }
.slabel.active { color: var(--gold); }
.sline { width: 52px; height: 1px; background: var(--border); margin-bottom: 22px; transition: background 0.5s; }
.sline.done { background: var(--gold); }

/* ── Idea card ── */
.idea-card {
    background: var(--bg2);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.6rem 1.8rem;
    margin-bottom: 1.2rem;
    position: relative;
    overflow: hidden;
    animation: slideUp 0.5s ease both;
}
.idea-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; bottom: 0;
    width: 3px;
}
.idea-card.c0::before { background: var(--gold); }
.idea-card.c1::before { background: var(--lime); }
.idea-card.c2::before { background: var(--coral); }
.idea-card.c3::before { background: #7eb8e0; }
.idea-card.c4::before { background: #c47ee0; }

.idea-num {
    font-family: 'Fraunces', serif;
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 0.4rem;
}
.idea-title {
    font-family: 'Fraunces', serif;
    font-size: 1.3rem;
    font-weight: 700;
    color: var(--text);
    margin-bottom: 0.6rem;
    line-height: 1.2;
}
.idea-desc {
    font-size: 0.86rem;
    font-weight: 300;
    color: #a8a494;
    line-height: 1.75;
    margin-bottom: 1rem;
}
.idea-section-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.6rem;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 0.4rem;
}
.skill-tag {
    display: inline-block;
    background: var(--bg3);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 2px 10px;
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
    color: var(--text);
    margin: 2px 3px 2px 0;
}
.step-list {
    font-size: 0.82rem;
    font-weight: 300;
    color: #a8a494;
    line-height: 1.8;
    padding-left: 1.2rem;
    margin: 0.3rem 0 0;
}
.step-list li { margin-bottom: 0.2rem; }

/* ── Score panel ── */
.score-wrap {
    background: var(--bg2);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.6rem;
    position: relative;
    animation: slideUp 0.5s ease 0.15s both;
}
.score-wrap::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0; height: 2px;
    border-radius: 12px 12px 0 0;
    background: linear-gradient(90deg, var(--gold), var(--lime));
}
.score-big {
    font-family: 'Fraunces', serif;
    font-size: 5rem;
    font-weight: 900;
    line-height: 1;
    text-align: center;
    color: var(--gold);
}
.score-denom {
    font-family: 'DM Mono', monospace;
    font-size: 0.62rem;
    letter-spacing: 0.2em;
    color: var(--muted);
    text-align: center;
    text-transform: uppercase;
    margin-top: 0.2rem;
}
.bar-track {
    background: var(--bg3);
    border-radius: 3px; height: 4px;
    margin: 1rem 0 0.3rem; overflow: hidden;
}
.bar-fill {
    height: 100%; border-radius: 3px;
    background: linear-gradient(90deg, var(--gold), var(--lime));
    transition: width 1.8s cubic-bezier(0.22,1,0.36,1);
}
.crit-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.45rem 0;
    border-bottom: 1px solid var(--faint);
}
.crit-row:last-child { border-bottom: none; }
.crit-name { font-family: 'DM Mono', monospace; font-size: 0.63rem; letter-spacing: 0.1em; text-transform: uppercase; color: var(--muted); }
.crit-val  { font-family: 'DM Mono', monospace; font-size: 0.78rem; color: var(--gold); }
.feedback-card {
    background: var(--bg3);
    border-left: 2px solid var(--coral);
    border-radius: 0 6px 6px 0;
    padding: 0.9rem 1rem;
    margin-top: 1.2rem;
    font-size: 0.78rem;
    font-weight: 300;
    color: #8a8474;
    line-height: 1.7;
}
.feedback-card strong {
    display: block;
    font-family: 'DM Mono', monospace;
    font-size: 0.6rem;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: var(--coral);
    margin-bottom: 0.4rem;
    font-weight: 400;
}

/* ── Misc ── */
.streamlit-expanderHeader {
    background: var(--bg2) !important;
    border: 1px solid var(--border) !important;
    border-radius: 6px !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.72rem !important;
    color: var(--muted) !important;
}
.stStatus { background: var(--bg2) !important; border-color: var(--border) !important; }
hr { border-color: var(--border) !important; }

/* ── Animations ── */
@keyframes popIn {
    from { opacity: 0; transform: translateY(10px); }
    to   { opacity: 1; transform: translateY(0); }
}
@keyframes slideUp {
    from { opacity: 0; transform: translateY(18px); }
    to   { opacity: 1; transform: translateY(0); }
}
@keyframes glowPulse {
    0%,100% { box-shadow: 0 0 0 0 rgba(232,184,75,0.4); }
    50%      { box-shadow: 0 0 0 7px rgba(232,184,75,0); }
}
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="spark-header">
    <div class="spark-tag">Agentic AI System &nbsp;·&nbsp; v1.0</div>
    <div class="spark-title">Idea<em>Spark</em></div>
    <div class="spark-sub">AI-powered project idea generator — research-backed, judge-evaluated</div>
</div>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
DOMAINS = [
    "IoT (Internet of Things)",
    "Web Development",
    "Machine Learning / AI",
    "Mobile App Development",
    "Cybersecurity",
    "Data Science",
    "Blockchain",
    "AR / VR",
    "Robotics",
    "Cloud Computing",
    "Game Development",
    "Open Source / Dev Tools",
]

LEVELS = ["Beginner", "Intermediate", "Advanced"]

with st.sidebar:
    st.markdown("""
<div style="font-family:'DM Mono',monospace;font-size:0.65rem;letter-spacing:0.2em;
text-transform:uppercase;color:#e8b84b;padding:0.4rem 0 1.2rem;">// Your Preferences</div>
""", unsafe_allow_html=True)

    domain = st.selectbox("Domain of Interest", DOMAINS, label_visibility="visible")
    level  = st.selectbox("Skill Level", LEVELS, label_visibility="visible")
    custom = st.text_input(
        "Specific Interest (optional)",
        placeholder="e.g. smart home, healthcare, games...",
        label_visibility="visible"
    )

    st.markdown("<br>", unsafe_allow_html=True)
    generate_btn = st.button("✦ Generate Ideas", type="primary", use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
<div style="font-family:'DM Mono',monospace;font-size:0.65rem;line-height:2.2;color:#3a3a30;">
<span style="color:#e8b84b">Tavily</span> — Trend Research<br>
<span style="color:#b8e04a">Gemini</span> — Idea Generation<br>
<span style="color:#e86b4a">Judge</span> — Quality Evaluation
</div>
""", unsafe_allow_html=True)

# ── Helpers ───────────────────────────────────────────────────────────────────
ACCENT_CLASSES = ["c0", "c1", "c2", "c3", "c4"]


def render_steps(current: int):
    labels = ["Research", "Generate", "Evaluate"]
    html = '<div class="steps-row">'
    for i, label in enumerate(labels):
        if i < current:
            circle = f'<div class="scircle done">✓</div>'
            lclass = ""
        elif i == current:
            circle = f'<div class="scircle active">{i+1}</div>'
            lclass = "active"
        else:
            circle = f'<div class="scircle idle">{i+1}</div>'
            lclass = ""
        html += f'<div class="snode">{circle}<div class="slabel {lclass}">{label}</div></div>'
        if i < len(labels) - 1:
            cls = "done" if i < current else ""
            html += f'<div class="sline {cls}"></div>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)


def render_idea_card(idea: dict, index: int):
    accent = ACCENT_CLASSES[index % len(ACCENT_CLASSES)]
    skills_html = "".join(f'<span class="skill-tag">{s.strip()}</span>' for s in idea.get("skills", []))
    steps_html  = "".join(f'<li>{s.strip()}</li>' for s in idea.get("first_steps", []))

    st.markdown(f"""
<div class="idea-card {accent}" style="animation-delay:{index * 0.1}s">
    <div class="idea-num">Idea {index + 1} of 5</div>
    <div class="idea-title">{idea.get('title', 'Untitled')}</div>
    <div class="idea-desc">{idea.get('description', '')}</div>
    <div class="idea-section-label">Required Skills</div>
    <div style="margin-bottom:1rem">{skills_html}</div>
    <div class="idea-section-label">First Steps</div>
    <ol class="step-list">{steps_html}</ol>
</div>
""", unsafe_allow_html=True)


# ── Main flow ─────────────────────────────────────────────────────────────────
if generate_btn:
    step_ph = st.empty()

    with st.status("Running IdeaSpark agent…", expanded=True) as status:

        # Step 1 — Research
        with step_ph.container():
            render_steps(0)
        st.write("Researching trending projects and best practices…")
        try:
            trends = run_trend_research(domain, level, custom)
        except Exception as e:
            st.error(f"Research failed: {e}")
            st.stop()

        with st.expander("View trend research findings"):
            st.markdown(trends if trends else "_No research data retrieved — using domain knowledge._")

        # Step 2 — Generate
        with step_ph.container():
            render_steps(1)
        st.write("Generating 5 project ideas…")
        try:
            ideas = generate_ideas(domain, level, custom, trends)
        except Exception as e:
            st.error(f"Idea generation failed: {e}")
            st.stop()

        # Step 3 — Evaluate
        with step_ph.container():
            render_steps(2)
        st.write("Evaluating ideas with LLM Judge…")
        try:
            judgment = evaluate_ideas(ideas, domain, level)
        except Exception as e:
            judgment = {"score": "N/A", "feedback": f"Judge failed: {e}"}

        with step_ph.container():
            render_steps(3)
        status.update(label="Ideas ready!", state="complete")

    # ── Output ────────────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2 = st.columns([3, 1], gap="large")

    with col1:
        st.markdown(f"""
<div style="font-family:'DM Mono',monospace;font-size:0.65rem;letter-spacing:0.22em;
text-transform:uppercase;color:#e8b84b;margin-bottom:1.2rem;display:flex;
align-items:center;gap:8px;">
PROJECT IDEAS
<span style="flex:1;height:1px;background:#2a2a24;display:block"></span>
</div>
<div style="font-family:'DM Mono',monospace;font-size:0.7rem;color:#3a3a30;margin-bottom:1.5rem;">
Domain: {domain} &nbsp;·&nbsp; Level: {level}{f" &nbsp;·&nbsp; Focus: {custom}" if custom else ""}
</div>
""", unsafe_allow_html=True)

        for i, idea in enumerate(ideas):
            render_idea_card(idea, i)

    with col2:
        score         = judgment.get("score", "N/A")
        feedback      = judgment.get("feedback", "")
        originality   = judgment.get("originality", "–")
        doability     = judgment.get("doability", "–")
        learning      = judgment.get("learning", "–")

        try:
            pct = float(score) * 10
        except (ValueError, TypeError):
            pct = 0

        st.markdown(f"""
<div class="score-wrap">
    <div style="font-family:'DM Mono',monospace;font-size:0.62rem;letter-spacing:0.2em;
    text-transform:uppercase;color:#3a3a30;text-align:center;margin-bottom:0.5rem;">Judge Score</div>
    <div class="score-big">{score}</div>
    <div class="score-denom">Overall / 10</div>
    <div class="bar-track">
        <div class="bar-fill" style="width:{pct}%"></div>
    </div>
    <br>
    <div class="crit-row">
        <span class="crit-name">Originality</span>
        <span class="crit-val">{originality} / 10</span>
    </div>
    <div class="crit-row">
        <span class="crit-name">Doability</span>
        <span class="crit-val">{doability} / 10</span>
    </div>
    <div class="crit-row">
        <span class="crit-name">Learning Value</span>
        <span class="crit-val">{learning} / 10</span>
    </div>
    <div class="feedback-card">
        <strong>Judge Feedback</strong>
        {feedback}
    </div>
</div>
""", unsafe_allow_html=True)
