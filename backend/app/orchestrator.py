
from backend.app.schemas import (
    CustomerEnquiry,
    CustomerAnalysis,
    ResolutionResult
)

from backend.app.agents.customer_intelligence_agent import (
    CustomerIntelligenceAgent
)

from backend.app.agents.resolution_strategy_agent import (
    ResolutionStrategyAgent
)

from backend.app.business_rules.priority_engine import (
    PriorityEngine
)

from backend.app.business_rules.approval_engine import (
    ApprovalEngine
)

from backend.app.business_rules.response_quality_validator import (
    ResponseQualityValidator
)


class SupportOrchestrator:

    def __init__(
        self,
        provider_manager
    ):
        self.agent1 = CustomerIntelligenceAgent(
            provider_manager=provider_manager,
            provider_name="ollama"
        )

        self.agent2 = ResolutionStrategyAgent(
            provider_manager=provider_manager,
            provider_name="groq"
        )

        self.priority_engine = PriorityEngine()
        self.approval_engine = ApprovalEngine()

    def process_enquiry(
        self,
        enquiry: CustomerEnquiry
    ) -> dict:

        # STEP 1: Agent 1 analyses the customer enquiry.
        analysis_result = self.agent1.analyze(enquiry)

        analysis = CustomerAnalysis.model_validate(
            analysis_result["analysis"]
        )

        # STEP 2: Python independently calculates priority.
        final_priority = (
            self.priority_engine.calculate_priority(analysis)
        )

        # STEP 3: Agent 2 receives Agent 1's analysis.
        resolution_result = self.agent2.generate_resolution(
            enquiry=enquiry,
            analysis=analysis
        )

        resolution = ResolutionResult.model_validate(
            resolution_result["resolution"]
        )

        # STEP 4: Python validates Agent 2's response.
        quality_validation = ResponseQualityValidator.validate(
            enquiry=enquiry.model_dump(),
            analysis=analysis.model_dump(),
            resolution=resolution.model_dump()
        )

        # STEP 5: Python makes the final approval decision.
        decision = self.approval_engine.evaluate(
            analysis=analysis,
            resolution=resolution,
            final_priority=final_priority,
            quality_validation=quality_validation
        )

        # STEP 6: Return the complete processing result.
        return {
            "status": "processed",

            "customer_enquiry": enquiry.model_dump(),

            "agent_1": {
                "analysis": analysis.model_dump(),
                "provider": analysis_result["provider_used"],
                "fallback_used": analysis_result["fallback_used"]
            },

            "agent_2": {
                "resolution": resolution.model_dump(),
                "provider": resolution_result["provider_used"],
                "fallback_used": resolution_result["fallback_used"]
            },

            "quality_validation": quality_validation,

            "business_decision": decision.model_dump(),

            "communication": {
                "approval_required": (
                    decision.human_approval_required
                ),
                "automatic_sending_allowed": (
                    decision.automation_allowed
                ),
                "message_status": (
                    "pending_human_approval"
                    if decision.human_approval_required
                    else "eligible_for_automatic_processing"
                )
            }
        }
