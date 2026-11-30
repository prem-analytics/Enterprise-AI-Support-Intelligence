
import os
import json

from dotenv import load_dotenv

from backend.app.schemas import CustomerEnquiry

from backend.app.providers.ollama_provider import OllamaProvider
from backend.app.providers.groq_provider import GroqProvider
from backend.app.providers.provider_manager import ProviderManager

from backend.app.orchestrator import SupportOrchestrator


load_dotenv()

# Configure AI providers.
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

# Configure provider manager.
manager = ProviderManager(
    providers=providers,
    fallback_enabled=True,
    fallback_provider="ollama"
)

# Create the orchestrator.
orchestrator = SupportOrchestrator(
    provider_manager=manager
)

# Sample customer enquiry.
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

print("\nStarting enterprise support processing...")

result = orchestrator.process_enquiry(enquiry)

print("\n===== COMPLETE ORCHESTRATOR RESULT =====")
print(json.dumps(result, indent=2))

# Verify important business conditions.
assert result["status"] == "processed"

assert result["agent_1"]["provider"] in [
    "ollama", "groq"
]

assert result["agent_2"]["provider"] in [
    "ollama", "groq"
]

assert result["business_decision"]["final_priority"] in [
    "low", "medium", "high", "critical"
]

if result["business_decision"]["human_approval_required"]:
    assert result["communication"]["automatic_sending_allowed"] is False

    assert result["communication"]["message_status"] == (
        "pending_human_approval"
    )

print("\nAll orchestrator validation checks passed!")
