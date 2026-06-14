<div align="center">

# 🛡️ AI Code Sentinel

### Autonomous GitHub PR Code Review Bot

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com)
[![OpenAI](https://img.shields.io/badge/GPT--4o-Review-412991?style=for-the-badge&logo=openai)](https://openai.com)
[![GitHub App](https://img.shields.io/badge/GitHub-App-181717?style=for-the-badge&logo=github)](https://docs.github.com/en/apps)

**A GitHub App that automatically reviews every PR — AST-based Python analysis, 10-pattern security scanner, and GPT-4o code review with structured issues, severity scores, and merge recommendations.**

</div>

---

## 🔍 What It Does

On every PR open or push, AI Code Sentinel:

1. **Fetches the diff** via GitHub App API (JWT auth → installation token)
2. **AST Analysis** — Parses Python files for dangerous calls (`eval`, `exec`, `pickle.loads`), cyclomatic complexity > 10, import analysis
3. **Security Scan** — 10 regex patterns: hardcoded secrets, SQL injection, XSS, disabled SSL, weak crypto, debug flags
4. **GPT-4o Review** — Scores 0–100, classifies issues by severity/category, proposes concrete fixes
5. **Posts comment** — Formatted markdown with severity icons, security findings, and merge recommendation

## 🏗️ Architecture

```
GitHub PR Event
      │
      ▼
POST /webhook/github
  │ (HMAC-SHA256 verified)
  │
  ├──▶ get_pr_diff() — GitHub App JWT auth
  ├──▶ scan_diff() — 10-pattern security scanner
  ├──▶ analyze_python() — AST cyclomatic complexity + dangerous calls
  └──▶ review_diff() — GPT-4o structured JSON review
              │
              ▼
      post_pr_comment() — formatted markdown posted to PR
```

## 🚀 Setup

```bash
git clone https://github.com/Sriruthuhasa/ai-code-sentinel
cd ai-code-sentinel
cp .env.example .env  # fill in GitHub App credentials + OpenAI key
docker compose up -d

# Register GitHub App webhook → http://your-server:8000/webhook/github
# Events to subscribe: Pull requests → opened, synchronize
```

## 🔐 Security Patterns Detected

| ID | Severity | Pattern |
|----|----------|---------|
| SEC001 | HIGH | Hardcoded password |
| SEC002 | HIGH | Hardcoded API key |
| SEC004 | CRITICAL | Private key in source |
| SEC005 | MEDIUM | SQL injection via string concat |
| SEC006 | MEDIUM | XSS via innerHTML |
| SEC007 | HIGH | SSL verification disabled |
| SEC010 | MEDIUM | Weak hash (MD5/SHA1) |

## 📄 License

MIT
