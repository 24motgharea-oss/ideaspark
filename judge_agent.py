"""judge_agent.py — LLM-as-Judge for IdeaSpark"""
import os
import re
from dotenv import load_dotenv
load_dotenv()

from google import genai

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
MODEL  = "models/gemini-2.0-flash-lite"

JUDGE_PROMPT = """You are an expert evaluator of student project ideas.

Domain: {domain}
Skill Level: {level}

Project ideas to evaluate:
{ideas_text}

Score the ENTIRE SET of 5 ideas collectively on these 3 criteria (0–10 each):

1. Originality (0–10): Are the ideas creative and non-obvious? Do they go beyond the typical tutorial projects?
2. Doability (0–10): Can a {level} student realistically build these with available tools and time?
3. Learning Value (0–10): Will building these projects genuinely grow the student's skills?

Respond in EXACTLY this format (no extra text):
ORIGINALITY: <score>
DOABILITY: <score>
LEARNING: <score>
OVERALL: <score>
FEEDBACK: <one or two sentences on the most important improvement for this set of ideas>"""


def format_ideas_for_judge(ideas: list[dict]) -> str:
    lines = []
    for i, idea in enumerate(ideas, 1):
        lines.append(f"{i}. {idea.get('title', 'Untitled')}: {idea.get('description', '')}")
    return "\n".join(lines)


def parse_judgment(raw: str) -> dict:
    result = {}
    patterns = {
        "originality": r"ORIGINALITY:\s*([\d.]+)",
        "doability":   r"DOABILITY:\s*([\d.]+)",
        "learning":    r"LEARNING:\s*([\d.]+)",
        "score":       r"OVERALL:\s*([\d.]+)",
        "feedback":    r"FEEDBACK:\s*(.+)",
    }
    for key, pattern in patterns.items():
        match = re.search(pattern, raw, re.IGNORECASE | re.DOTALL)
        if match:
            result[key] = match.group(1).strip()

    # Fallback overall score
    if "score" not in result:
        sub = [float(result[k]) for k in ["originality", "doability", "learning"] if k in result]
        result["score"] = round(sum(sub) / len(sub), 1) if sub else "N/A"

    if "feedback" not in result:
        result["feedback"] = "No specific feedback provided."

    return result


def evaluate_ideas(ideas: list[dict], domain: str, level: str) -> dict:
    """
    Evaluate the full set of 5 ideas using an LLM judge.

    Args:
        ideas:  List of idea dicts from idea_agent
        domain: Selected domain
        level:  Skill level

    Returns:
        dict with score, originality, doability, learning, feedback
    """
    if not ideas:
        return {"score": 0, "feedback": "No ideas to evaluate."}

    ideas_text = format_ideas_for_judge(ideas)
    prompt = JUDGE_PROMPT.format(domain=domain, level=level, ideas_text=ideas_text)

    try:
        response = client.models.generate_content(model=MODEL, contents=prompt)
        return parse_judgment(response.text)
    except Exception as e:
        return {"score": "N/A", "feedback": f"Judge API call failed: {e}"}
