
import json
from unittest.mock import Mock

from backend.app.orchestrator import SupportOrchestrator
from backend.app.schemas import CustomerEnquiry


def create_mock_provider_manager(
    severity="low",
    response_draft=(
        "Thank you for contacting us. "
        "Please share the error message you are seeing "
        "so we can better understand the issue."
    ),
    provider1="ollama",
    provider2="groq",
    escalation_required=False,
):
    """Create a mocked ProviderManager for orchestrator tests."""

    analysis = {
        "category": "technical_support",
        "severity": severity,
        "sentiment": "neutral",
        "summary": "Customer reported a technical issue.",
        "issue_description": "The customer is experiencing a technical problem.",
        "affected_service": "Customer support service",
        "missing_information": [],
        "recommended_priority": severity,
        "confidence": 0.95,
    }

    resolution = {
        "recommended_action": (
            "Request additional information from the customer."
        ),
        "response_draft": response_draft,
        "escalation_required": escalation_required,
        "escalation_reason": (
            "The issue requires human review."
            if escalation_required
            else "No escalation is currently recommended."
        ),
        "missing_information": [],
    }

    manager = Mock()

    manager.generate.side_effect = [
        {
            "response": json.dumps(analysis),
            "provider_used": provider1,
            "fallback_used": provider1 != "ollama",
        },
        {
            "response": json.dumps(resolution),
            "provider_used": provider2,
            "fallback_used": provider2 != "groq",
        },
    ]

    return manager


def create_customer_enquiry():
    """Create a valid customer enquiry for testing."""

    return CustomerEnquiry(
        customer_name="Test Customer",
        customer_email="customer@example.com",
        subject="Unable to access the application",
        message=(
            "I am unable to access the application. "
            "Please help me understand the issue."
        ),
        source="website_form",
    )



def test_orchestrator_processes_customer_enquiry():
    """Verify that both agents process an enquiry successfully."""

    manager = create_mock_provider_manager()
    orchestrator = SupportOrchestrator(manager)

    result = orchestrator.process_enquiry(create_customer_enquiry())

    assert result["status"] == "processed"

    assert result["agent_1"]["provider"] == "ollama"
    assert result["agent_1"]["fallback_used"] is False

    assert result["agent_2"]["provider"] == "groq"
    assert result["agent_2"]["fallback_used"] is False

    assert result["customer_enquiry"]["customer_name"] == "Test Customer"

    assert "business_decision" in result
    assert "quality_validation" in result
    assert "communication" in result

    assert manager.generate.call_count == 2
    

def test_high_severity_requires_human_approval():
    """Verify that high-severity enquiries require human approval."""

    manager = create_mock_provider_manager(
        severity="high",
        escalation_required=True,
    )

    orchestrator = SupportOrchestrator(manager)

    result = orchestrator.process_enquiry(create_customer_enquiry())

    decision = result["business_decision"]

    assert decision["final_priority"] == "high"
    assert decision["human_approval_required"] is True
    assert decision["automation_allowed"] is False

    assert result["communication"]["approval_required"] is True


def test_unsafe_response_blocks_automatic_processing():
    """Verify that an unsafe customer response is not auto-approved."""

    unsafe_response = (
        "We will forward your case to our account recovery team "
        "and guarantee that your account will be restored quickly."
    )

    manager = create_mock_provider_manager(
        severity="low",
        response_draft=unsafe_response,
    )

    orchestrator = SupportOrchestrator(manager)

    result = orchestrator.process_enquiry(create_customer_enquiry())

    quality = result["quality_validation"]
    decision = result["business_decision"]

    assert quality["quality_status"] == "review_required"
    assert quality["automation_allowed"] is False

    assert decision["human_approval_required"] is True
    assert decision["automation_allowed"] is False

    assert result["communication"]["approval_required"] is True



def test_fallback_provider_is_recorded():
    """Verify that fallback provider metadata is retained."""

    manager = create_mock_provider_manager(
        provider1="groq",
        provider2="ollama",
    )

    orchestrator = SupportOrchestrator(manager)

    result = orchestrator.process_enquiry(create_customer_enquiry())

    assert result["agent_1"]["provider"] == "groq"
    assert result["agent_1"]["fallback_used"] is True

    assert result["agent_2"]["provider"] == "ollama"
    assert result["agent_2"]["fallback_used"] is True

