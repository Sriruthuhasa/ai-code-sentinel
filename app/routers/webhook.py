import hashlib, hmac, json
from fastapi import APIRouter, Request, HTTPException, BackgroundTasks
from app.config import settings
from app.services.github_client import get_installation_token, get_pr_diff, post_pr_comment, format_review_comment
from app.services.llm_reviewer import review_diff
from app.analyzers.security_scanner import scan_diff
from app.analyzers.ast_analyzer import analyze_python

router = APIRouter(prefix="/webhook", tags=["GitHub Webhook"])

def verify_signature(body: bytes, signature: str) -> bool:
    expected = hmac.new(settings.GITHUB_WEBHOOK_SECRET.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(f"sha256={expected}", signature)

async def process_pr(payload: dict):
    pr = payload["pull_request"]
    installation_id = payload["installation"]["id"]
    owner = payload["repository"]["owner"]["login"]
    repo = payload["repository"]["name"]
    pr_number = pr["number"]

    token = await get_installation_token(installation_id)
    diff = await get_pr_diff(owner, repo, pr_number, token)

    llm_review = await review_diff(diff, pr["title"], pr.get("body") or "")
    security_findings = scan_diff(diff)

    py_issues = []
    for line in diff.splitlines():
        if line.startswith("+") and not line.startswith("+++"):
            report = analyze_python(line[1:])
            py_issues.extend(report.issues)

    comment = format_review_comment(llm_review, security_findings, py_issues)
    await post_pr_comment(owner, repo, pr_number, comment, token)

@router.post("/github")
async def github_webhook(request: Request, background_tasks: BackgroundTasks):
    body = await request.body()
    sig = request.headers.get("X-Hub-Signature-256", "")
    if settings.GITHUB_WEBHOOK_SECRET and not verify_signature(body, sig):
        raise HTTPException(403, "Invalid signature")
    event = request.headers.get("X-GitHub-Event")
    payload = json.loads(body)
    if event == "pull_request" and payload.get("action") in ("opened", "synchronize"):
        background_tasks.add_task(process_pr, payload)
    return {"status": "accepted"}

@router.post("/review/manual")
async def manual_review(request: Request):
    body = await request.json()
    diff = body.get("diff", "")
    title = body.get("title", "Manual Review")
    description = body.get("description", "")
    review = await review_diff(diff, title, description)
    security = scan_diff(diff)
    return {"review": review, "security_findings": [f.__dict__ for f in security]}
