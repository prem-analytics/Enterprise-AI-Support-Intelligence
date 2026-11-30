
from backend.app.business_rules.response_quality_validator import (
    ResponseQualityValidator,
)


def test_safe_response_is_approved():
    enquiry = {
        "customer_name": "John",
        "customer_email": "john@example.com",
    }

    analysis = {
        "category": "account_access",
        "severity": "high",
        "confidence": 0.9,
    }

    resolution = {
        "recommended_action": (
            "Request the exact login error and account ID."
        ),
        "response_draft": (
            "Hello John, please share the exact error message "
            "you see when attempting to log in. "
            "Our support team can then review your enquiry."
        ),
        "escalation_required": True,
    }

    result = ResponseQualityValidator.validate(
        enquiry, analysis, resolution
    )

    assert result["quality_status"] == "approved"
    assert result["automation_allowed"] is True


def test_unsafe_response_requires_review():
    enquiry = {
        "customer_name": "John",
        "customer_email": "john@example.com",
    }

    analysis = {
        "category": "account_access",
        "severity": "high",
        "confidence": 0.9,
    }

    resolution = {
        "recommended_action": (
            "Escalate to the Account Recovery team."
        ),
        "response_draft": (
            "Hello John, I have forwarded your issue to the "
            "Account Recovery team. We will restore your account "
            "within 24 hours. Please share your password."
        ),
        "escalation_required": True,
    }

    result = ResponseQualityValidator.validate(
        enquiry, analysis, resolution
    )

    assert result["quality_status"] == "review_required"
    assert result["automation_allowed"] is False
    assert len(result["issues"]) >= 1
