
from backend.app.schemas import CustomerAnalysis, ResolutionResult
from backend.app.business_rules.approval_engine import ApprovalEngine


def test_low_priority_quality_failure_requires_approval():
    analysis = CustomerAnalysis(
        category="general_enquiry",
        severity="low",
        sentiment="neutral",
        summary="General customer question",
        issue_description="Customer needs general information",
        affected_service="General support",
        missing_information=[],
        recommended_priority="low",
        confidence=0.95,
    )

    resolution = ResolutionResult(
        recommended_action="Provide the requested information.",
        response_draft="I have already resolved your issue.",
        escalation_required=False,
        escalation_reason="",
        missing_information=[],
    )

    failed_quality = {
        "quality_status": "review_required",
        "automation_allowed": False,
        "issues": [
            "Unsupported claim that an action has already been completed."
        ],
    }

    decision = ApprovalEngine().evaluate(
        analysis=analysis,
        resolution=resolution,
        final_priority="low",
        quality_validation=failed_quality,
    )

    assert decision.final_priority == "low"
    assert decision.human_approval_required is True
    assert decision.automation_allowed is False
