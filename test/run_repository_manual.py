
import asyncio

from sqlalchemy import func, select

from backend.app.database.database import (
    AsyncSessionLocal,
    close_db,
)
from backend.app.database.models import (
    SupportTicket,
    AgentExecution,
    SupportDecision,
    CommunicationLog,
)
from backend.app.database.repository import SupportRepository


async def main():

    sample_result = {
        "status": "processed",

        "customer_enquiry": {
            "customer_name": "John",
            "customer_email": "john@example.com",
            "subject": "Unable to access business account",
            "message": "I cannot log into my business account.",
            "source": "gmail",
        },

        "agent_1": {
            "analysis": {
                "category": "account_access",
                "severity": "high",
                "confidence": 0.9,
            },
            "provider": "ollama",
            "fallback_used": False,
        },

        "agent_2": {
            "resolution": {
                "recommended_action": "Request the exact error message.",
                "response_draft": (
                    "Hello John, please share the exact error message."
                ),
                "escalation_required": True,
                "escalation_reason": "High severity issue.",
                "missing_information": ["Exact error message"],
            },
            "provider": "groq",
            "fallback_used": False,
        },

        "quality_validation": {
            "quality_status": "review_required",
            "automation_allowed": False,
            "issues": ["High priority requires human review."],
            "validator": "python_business_rules",
        },

        "business_decision": {
            "final_priority": "high",
            "human_approval_required": True,
            "automation_allowed": False,
            "approval_reasons": [
                "High priority requires human review."
            ],
        },

        "communication": {
            "approval_required": True,
            "automatic_sending_allowed": False,
            "message_status": "pending_human_approval",
        },
    }

    print("\n===== REPOSITORY SAVE TEST =====")

    saved = await SupportRepository.save_processing_result(
        sample_result
    )

    print("Save result:", saved)

    assert saved["database_status"] == "saved"

    print("\n===== REPOSITORY RETRIEVAL TEST =====")

    retrieved = await SupportRepository.get_ticket_by_ticket_id(
        saved["ticket_id"]
    )

    assert retrieved is not None
    assert retrieved["customer_email"] == "john@example.com"
    assert len(retrieved["agent_executions"]) == 2
    assert retrieved["decision"]["final_priority"] == "high"
    assert retrieved["decision"]["quality_status"] == "review_required"
    assert len(retrieved["communication_logs"]) == 1
    assert (
        retrieved["communication_logs"][0]["sending_status"]
        == "not_sent"
    )

    print("Ticket ID:", retrieved["ticket_id"])
    print("Customer:", retrieved["customer_name"])
    print("Agent executions:", len(retrieved["agent_executions"]))
    print("Priority:", retrieved["decision"]["final_priority"])
    print("Quality:", retrieved["decision"]["quality_status"])
    print(
        "Communication status:",
        retrieved["communication_logs"][0]["sending_status"],
    )

    print("\n===== DATABASE RECORD COUNT =====")

    async with AsyncSessionLocal() as session:

        for model in [
            SupportTicket,
            AgentExecution,
            SupportDecision,
            CommunicationLog,
        ]:
            count = await session.scalar(
                select(func.count()).select_from(model)
            )
            print(f"{model.__tablename__}: {count}")

    print("\nREPOSITORY SAVE AND RETRIEVAL TEST PASSED!")

    await close_db()


if __name__ == "__main__":
    asyncio.run(main())
