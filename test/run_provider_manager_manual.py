
import os

from dotenv import load_dotenv

from backend.app.providers.ollama_provider import OllamaProvider
from backend.app.providers.groq_provider import GroqProvider
from backend.app.providers.provider_manager import ProviderManager

load_dotenv()

providers = {
    "ollama": OllamaProvider(
        base_url=os.getenv(
            "OLLAMA_BASE_URL",
            "http://localhost:11434"
        ),
        model=os.getenv("OLLAMA_MODEL", "qwen3:4b")
    ),
    "groq": GroqProvider(
        api_key=os.environ["GROQ_API_KEY"],
        model=os.getenv(
            "GROQ_MODEL",
            "openai/gpt-oss-20b"
        )
    )
}

manager = ProviderManager(
    providers=providers,
    fallback_enabled=True,
    fallback_provider="ollama"
)

system_prompt = (
    "You are an enterprise customer support assistant. "
    "Answer concisely and professionally."
)

user_prompt = (
    "A customer cannot log in to their business account. "
    "Give three initial troubleshooting steps."
)

for provider_name in ["ollama", "groq"]:

    print(f"\nTesting provider: {provider_name}")

    result = manager.generate(
        provider_name=provider_name,
        system_prompt=system_prompt,
        user_prompt=user_prompt
    )

    print("Provider used:", result["provider_used"])
    print("Fallback used:", result["fallback_used"])
    print("AI response:", result["response"])
