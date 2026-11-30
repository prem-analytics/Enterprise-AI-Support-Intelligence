
from backend.app.schemas import (
    CustomerAnalysis,
    ResolutionResult,
    BusinessDecision
)


class ApprovalEngine:

    SENSITIVE_CATEGORIES = {
        "payment",
        "billing",
        "security",
        "data_loss",
        "account_compromise",
        "fraud"
    }

    def evaluate(
        self,
        analysis: CustomerAnalysis,
        resolution: ResolutionResult,
        final_priority: str,
        quality_validation: dict | None = None
    ) -> BusinessDecision:

        reasons = []

        # 1. High and critical priority cases require review.
        if final_priority in ["high", "critical"]:
            reasons.append(
                f"{final_priority.title()} priority requires human review."
            )

        # 2. Sensitive issue categories require review.
        category = analysis.category.lower()

        if category in self.SENSITIVE_CATEGORIES:
            reasons.append(
                f"Sensitive category requires review: {category}."
            )

        # 3. Low-confidence analysis requires review.
        if analysis.confidence < 0.65:
            reasons.append(
                "AI analysis confidence is below 0.65."
            )

        # 4. Agent 2 may recommend escalation.
        if resolution.escalation_required:
            reasons.append(
                "Agent 2 recommends human escalation."
            )

        # 5. Quality validation must pass before automation.
        if quality_validation is None:
            reasons.append(
                "Response quality validation was not performed."
            )

        elif quality_validation.get("quality_status") != "approved":

            quality_issues = quality_validation.get("issues", [])

            if quality_issues:
                for issue in quality_issues:
                    reasons.append(
                        f"Response quality check failed: {issue}"
                    )
            else:
                reasons.append(
                    "Response quality validation did not approve the response."
                )

        # 6. Final approval decision.
        approval_required = len(reasons) > 0

        return BusinessDecision(
            final_priority=final_priority,
            human_approval_required=approval_required,
            approval_reasons=reasons,
            automation_allowed=not approval_required
        )
