from backend.app.schemas import (
    CustomerAnalysis,
    ResolutionResult
)

from backend.app.business_rules.priority_engine import (
    PriorityEngine
)

from backend.app.business_rules.approval_engine import (
    ApprovalEngine
)


analysis = CustomerAnalysis(
    category="account_access",
    severity="high",
    sentiment="frustrated",
    summary="Customer cannot access account",
    issue_description="Login attempts are failing",
    affected_service="Business account",
    missing_information=[
        "business name",
        "exact login error message"
    ],
    recommended_priority="high",
    confidence=0.90
)

resolution = ResolutionResult(
    recommended_action=(
        "Request missing information and investigate "
        "the account access issue."
    ),
    response_draft=(
        "Our support team will review your enquiry."
    ),
    escalation_required=True,
    escalation_reason=(
        "High severity account access issue."
    ),
    missing_information=[
        "business name",
        "exact login error message"
    ]
)

priority_engine = PriorityEngine()
approval_engine = ApprovalEngine()

final_priority = priority_engine.calculate_priority(
    analysis
)

decision = approval_engine.evaluate(
    analysis=analysis,
    resolution=resolution,
    final_priority=final_priority
)

print("\n===== BUSINESS RULES RESULT =====")
print(decision.model_dump_json(indent=2))

assert decision.final_priority == "high"
assert decision.human_approval_required is True
assert decision.automation_allowed is False

print("\nBusiness rules test passed!")
