
import os
from dotenv import load_dotenv

load_dotenv()


class Settings:

    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    GROQ_MODEL = os.getenv(
        "GROQ_MODEL",
        "openai/gpt-oss-20b"
    )

    OLLAMA_BASE_URL = os.getenv(
        "OLLAMA_BASE_URL",
        "http://localhost:11434"
    )

    OLLAMA_MODEL = os.getenv(
        "OLLAMA_MODEL",
        "qwen3:4b"
    )

    SUPPORT_API_KEY = os.getenv("SUPPORT_API_KEY")
    APPROVAL_REVIEWER_EMAIL = os.getenv(
        "APPROVAL_REVIEWER_EMAIL"
    )


settings = Settings()
