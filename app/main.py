from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import webhook

app = FastAPI(
    title="AI Code Sentinel",
    description="GitHub PR review bot: AST analysis, security scanning, GPT-4o code review",
    version="1.0.0",
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.include_router(webhook.router)

@app.get("/health")
async def health(): return {"status": "ok"}
