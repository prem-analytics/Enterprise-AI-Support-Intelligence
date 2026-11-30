
from backend.app.business_rules.response_quality_validator import (
    ResponseQualityValidator,
)


def test_future_forwarding_commitment_is_rejected():
    enquiry = {}
    analysis = {"severity": "high"}

    resolution = {
        "response_draft": (
            "Once we have those details, "
            "we'll forward your case to our support team."
        ),
        "recommended_action": "Request the error message.",
        "escalation_required": True,
    }

    result = ResponseQualityValidator.validate(
        enquiry, analysis, resolution
    )

    assert result["quality_status"] == "review_required"
    assert result["automation_allowed"] is False


def test_resolution_speed_promise_is_rejected():
    enquiry = {}
    analysis = {"severity": "medium"}

    resolution = {
        "response_draft": (
            "We will help you resolve this as quickly as possible."
        ),
        "recommended_action": "Ask for the error message.",
        "escalation_required": False,
    }

    result = ResponseQualityValidator.validate(
        enquiry, analysis, resolution
    )

    assert result["quality_status"] == "review_required"
    assert result["automation_allowed"] is False


def test_internal_recommendation_is_not_customer_commitment():
    enquiry = {}
    analysis = {"severity": "medium"}

    resolution = {
        "response_draft": (
            "Please share the exact error message you see "
            "when attempting to log in."
        ),
        "recommended_action": (
            "Forward the case to the appropriate support team "
            "for investigation."
        ),
        "escalation_required": False,
    }

    result = ResponseQualityValidator.validate(
        enquiry, analysis, resolution
    )

    assert result["quality_status"] == "approved"
    assert result["automation_allowed"] is True
