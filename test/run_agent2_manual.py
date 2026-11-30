
import os

from dotenv import load_dotenv

from backend.app.schemas import (
    CustomerEnquiry,
    CustomerAnalysis
)

from backend.app.providers.ollama_provider import OllamaProvider
from backend.app.providers.groq_provider import GroqProvider
from backend.app.providers.provider_manager import ProviderManager

from backend.app.agents.customer_intelligence_agent import (
    CustomerIntelligenceAgent
)

from backend.app.agents.resolution_strategy_agent import (
    ResolutionStrategyAgent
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


# Original customer enquiry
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


# AGENT 1: Customer Intelligence
agent1 = CustomerIntelligenceAgent(
    provider_manager=manager,
    provider_name="ollama"
)

analysis_result = agent1.analyze(enquiry)

analysis = CustomerAnalysis.model_validate(
    analysis_result["analysis"]
)


print("\n===== AGENT 1 OUTPUT =====")
print(analysis.model_dump_json(indent=2))


# AGENT 2: Resolution Strategy
agent2 = ResolutionStrategyAgent(
    provider_manager=manager,
    provider_name="groq"
)

resolution_result = agent2.generate_resolution(
    enquiry=enquiry,
    analysis=analysis
)


print("\n===== AGENT 2 OUTPUT =====")
print(resolution_result["resolution"])

print("\n===== PROVIDER INFORMATION =====")
print("Agent 1 provider:", analysis_result["provider_used"])
print("Agent 1 fallback:", analysis_result["fallback_used"])

print("Agent 2 provider:", resolution_result["provider_used"])
print("Agent 2 fallback:", resolution_result["fallback_used"])

print("\nTwo-agent collaboration test completed.")
