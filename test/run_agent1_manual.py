
import os

from dotenv import load_dotenv

from backend.app.schemas import CustomerEnquiry

from backend.app.providers.ollama_provider import OllamaProvider
from backend.app.providers.groq_provider import GroqProvider
from backend.app.providers.provider_manager import ProviderManager

from backend.app.agents.customer_intelligence_agent import (
    CustomerIntelligenceAgent
)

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

agent = CustomerIntelligenceAgent(
    provider_manager=manager,
    provider_name="ollama"
)

enquiry = CustomerEnquiry(
    customer_name="John",
    customer_email="john@example.com",
    subject="Unable to access business account",
    message=(
        "I have been trying to log in for two hours. "
        "My business account keeps rejecting my credentials. "
        "This is affecting my daily operations. Please help."
    ),
    source="gmail"
)

result = agent.analyze(enquiry)

print("\n===== AGENT 1 ANALYSIS =====")
print(result)
