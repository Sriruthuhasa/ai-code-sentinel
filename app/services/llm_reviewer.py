"""LLM-powered code review — generates structured suggestions with severity + fix proposals."""
import json
from openai import AsyncOpenAI
from app.config import settings

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

REVIEW_SYSTEM = """You are an expert code reviewer with 15+ years of experience across Python, JavaScript, Go, and Rust.

Review the provided git diff and return a JSON object:
{
  "summary": "2-3 sentence overall assessment",
  "score": <0-100 quality score>,
  "issues": [
    {
      "severity": "critical|high|medium|low|info",
      "category": "bug|performance|security|style|maintainability",
      "line_hint": <approximate line number or null>,
      "title": "concise issue title",
      "description": "detailed explanation",
      "suggestion": "concrete fix or improvement"
    }
  ],
  "positives": ["good thing 1", "good thing 2"],
  "merge_recommendation": "approve|request_changes|comment"
}

Focus on: correctness, security, performance, maintainability, and test coverage."""

async def review_diff(diff: str, pr_title: str, pr_description: str) -> dict:
    truncated = diff[:settings.MAX_DIFF_LINES * 80]
    messages = [
        {"role": "system", "content": REVIEW_SYSTEM},
        {"role": "user", "content": f"PR: {pr_title}\n\nDescription: {pr_description}\n\nDiff:\n```\n{truncated}\n```"}
    ]
    r = await client.chat.completions.create(
        model=settings.LLM_MODEL,
        messages=messages,
        response_format={"type": "json_object"},
        temperature=0.1,
        max_tokens=2048,
    )
    return json.loads(r.choices[0].message.content)
