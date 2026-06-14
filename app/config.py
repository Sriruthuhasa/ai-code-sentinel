from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    OPENAI_API_KEY: str = ""
    GITHUB_APP_ID: str = ""
    GITHUB_PRIVATE_KEY: str = ""
    GITHUB_WEBHOOK_SECRET: str = ""
    LLM_MODEL: str = "gpt-4o"
    MAX_DIFF_LINES: int = 3000
    SECURITY_PATTERNS_FILE: str = "app/analyzers/security_patterns.json"
    class Config:
        env_file = ".env"

settings = Settings()
