"""idea_agent.py — Project idea generation for IdeaSpark"""
import os
import json
import re
from dotenv import load_dotenv
load_dotenv()

from google import genai

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
MODEL  = "models/gemini-2.0-flash-lite"

IDEA_PROMPT = """You are an expert mentor for engineering and computer science students.

Domain: {domain}
Skill Level: {level}
Specific Interest: {custom}

Trend Research from the web:
{trends}

Generate exactly 5 unique, creative project ideas suited to the domain and skill level above.
Each idea must be practical, buildable, and genuinely interesting.

Respond ONLY with a valid JSON array. No markdown, no explanation, just the JSON.
Format:
[
  {{
    "title": "Project title (short, punchy)",
    "description": "2-3 sentences describing what the project does, why it matters, and what makes it interesting.",
    "skills": ["Skill 1", "Skill 2", "Skill 3"],
    "first_steps": [
      "Step 1 — specific first action",
      "Step 2 — second concrete action",
      "Step 3 — third concrete action"
    ]
  }}
]

Rules:
- Ideas must match the skill level (beginner = no complex infra, advanced = sophisticated architecture)
- Each idea must be DIFFERENT from the others — no variations of the same concept
- Skills should be specific (e.g. "React", "Python Flask", "Arduino") not generic (e.g. "coding")
- First steps must be actionable and concrete, not vague
- Do NOT include numbering in the title"""


def clean_json(raw: str) -> str:
    """Strip markdown fences if Gemini wraps the JSON."""
    raw = raw.strip()
    raw = re.sub(r"^```json\s*", "", raw)
    raw = re.sub(r"^```\s*",     "", raw)
    raw = re.sub(r"\s*```$",     "", raw)
    return raw.strip()


def generate_ideas(domain: str, level: str, custom: str, trends: str) -> list[dict]:
    """
    Call Gemini to generate 5 project ideas as structured JSON.

    Args:
        domain:  Selected domain (e.g. "IoT")
        level:   Skill level (Beginner / Intermediate / Advanced)
        custom:  Optional specific interest
        trends:  Research summary from Tavily

    Returns:
        List of 5 idea dicts with title, description, skills, first_steps
    """
    prompt = IDEA_PROMPT.format(
        domain=domain,
        level=level,
        custom=custom if custom.strip() else "None specified",
        trends=trends if trends.strip() else "No trend data available — use domain knowledge.",
    )

    try:
        response = client.models.generate_content(model=MODEL, contents=prompt)
        raw      = clean_json(response.text)
        ideas    = json.loads(raw)

        # Validate structure
        validated = []
        for idea in ideas[:5]:
            validated.append({
                "title":       idea.get("title", "Untitled Project"),
                "description": idea.get("description", ""),
                "skills":      idea.get("skills", []),
                "first_steps": idea.get("first_steps", []),
            })
        return validated

    except json.JSONDecodeError:
        # Fallback: return a single error-indicating idea
        return [{
            "title":       "Generation Error",
            "description": "The idea generator returned an unexpected format. Please try again.",
            "skills":      [],
            "first_steps": ["Try regenerating with a slightly different domain or interest."],
        }]
    except Exception as e:
        raise RuntimeError(f"Idea generation failed: {e}")
