"""GitHub App JWT auth + PR comment poster."""
import time, httpx, jwt as pyjwt
from app.config import settings

def _generate_jwt() -> str:
    payload = {"iat": int(time.time()), "exp": int(time.time()) + 600, "iss": settings.GITHUB_APP_ID}
    return pyjwt.encode(payload, settings.GITHUB_PRIVATE_KEY, algorithm="RS256")

async def get_installation_token(installation_id: int) -> str:
    jwt = _generate_jwt()
    async with httpx.AsyncClient() as c:
        r = await c.post(
            f"https://api.github.com/app/installations/{installation_id}/access_tokens",
            headers={"Authorization": f"Bearer {jwt}", "Accept": "application/vnd.github.v3+json"}
        )
        return r.json()["token"]

async def post_pr_comment(owner: str, repo: str, pr_number: int, body: str, token: str):
    async with httpx.AsyncClient() as c:
        await c.post(
            f"https://api.github.com/repos/{owner}/{repo}/issues/{pr_number}/comments",
            json={"body": body},
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github.v3+json"}
        )

async def get_pr_diff(owner: str, repo: str, pr_number: int, token: str) -> str:
    async with httpx.AsyncClient() as c:
        r = await c.get(
            f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github.diff"}
        )
        return r.text

def format_review_comment(review: dict, security: list, ast_issues: list) -> str:
    severity_icons = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🔵", "info": "⚪"}
    lines = [
        f"## 🛡️ AI Code Sentinel Review\n",
        f"**Score:** {review.get('score', 'N/A')}/100 | **Recommendation:** `{review.get('merge_recommendation', 'comment')}`\n",
        f"### Summary\n{review.get('summary', '')}\n",
    ]
    if review.get("issues"):
        lines.append("### Issues Found\n")
        for issue in review["issues"]:
            icon = severity_icons.get(issue.get("severity", "info"), "⚪")
            lines.append(f"{icon} **[{issue['severity'].upper()}]** {issue['title']}\n> {issue['description']}\n\n💡 *{issue.get('suggestion', '')}*\n")
    if security:
        lines.append("### 🔐 Security Scan\n")
        for f in security:
            lines.append(f"🚨 **{f.severity}** `{f.pattern_id}`: {f.description}\n```\n{f.snippet}\n```\n")
    if review.get("positives"):
        lines.append(f"### ✅ Positives\n" + "\n".join(f"- {p}" for p in review["positives"]))
    lines.append("\n---\n*Powered by AI Code Sentinel + GPT-4o*")
    return "\n".join(lines)
