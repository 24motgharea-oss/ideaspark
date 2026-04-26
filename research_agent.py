"""research_agent.py — Tavily trend research for IdeaSpark"""
import os
from dotenv import load_dotenv
load_dotenv()

from tavily import TavilyClient

_client = None


def _get_client() -> TavilyClient:
    global _client
    if _client is None:
        api_key = os.environ.get("TAVILY_API_KEY")
        if not api_key:
            raise EnvironmentError("TAVILY_API_KEY not found. Check your .env file.")
        _client = TavilyClient(api_key=api_key)
    return _client


def search(query: str, max_results: int = 5) -> list[dict]:
    try:
        client = _get_client()
        response = client.search(
            query=query,
            search_depth="basic",
            max_results=max_results,
            include_answer=True,
        )
        return response.get("results", [])
    except Exception as e:
        print(f"[research_agent] Tavily error: {e}")
        return []


def filter_results(results: list[dict]) -> list[dict]:
    seen, filtered = set(), []
    for r in results:
        url     = r.get("url", "")
        content = r.get("content", "").strip()
        title   = r.get("title", "").strip()
        if url in seen or len(content) < 80 or not title:
            continue
        seen.add(url)
        filtered.append(r)
    return filtered


def format_results(query: str, results: list[dict]) -> str:
    if not results:
        return f"No useful results for: {query}\n"
    lines = [f"**{query}**\n"]
    for i, r in enumerate(results[:3], 1):
        title   = r.get("title", "Untitled")
        content = r.get("content", "")[:350]
        url     = r.get("url", "")
        lines.append(f"{i}. **{title}**\n{content}…\n[Source]({url})\n")
    return "\n".join(lines)


def run_trend_research(domain: str, level: str, custom: str = "") -> str:
    """
    Run 3 targeted Tavily searches:
    1. Trending projects in the domain
    2. Beginner/intermediate project ideas for the level
    3. Custom focus area (if provided)
    """
    focus = f" {custom}" if custom.strip() else ""
    queries = [
        f"trending {domain}{focus} projects 2025 2026",
        f"best {level.lower()} {domain} project ideas for students",
        f"popular {domain}{focus} open source beginner projects github",
    ]

    summaries = []
    for q in queries:
        raw      = search(q)
        filtered = filter_results(raw)
        summaries.append(format_results(q, filtered))

    return "\n---\n".join(summaries)
