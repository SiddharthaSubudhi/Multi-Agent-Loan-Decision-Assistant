import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini").lower()
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD")
    DB_NAME = os.getenv("DB_NAME", "loan_ai")
    MODEL_NAME = os.getenv("MODEL_NAME", "gemini-1.5-flash")

    @staticmethod
    def validate():
        required = ["DB_PASSWORD"]
        missing = [key for key in required if not os.getenv(key)]
        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")

        provider = os.getenv("LLM_PROVIDER", "gemini").lower()
        if provider == "gemini" and not os.getenv("GEMINI_API_KEY"):
            raise ValueError("Missing required environment variables: GEMINI_API_KEY")
        if provider == "anthropic" and not os.getenv("ANTHROPIC_API_KEY"):
            raise ValueError("Missing required environment variables: ANTHROPIC_API_KEY")
