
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


TICKET_ID = "TKT-20261126-12B03FD3"


async def main():

    print("\n===== API TICKET DATABASE VERIFICATION =====")

    ticket = await SupportRepository.get_ticket_by_ticket_id(
        TICKET_ID
    )

    assert ticket is not None, "Ticket not found!"

    print("Ticket ID:", ticket["ticket_id"])
    print("Customer:", ticket["customer_name"])
    print("Source:", ticket["source"])

    print("\n===== AGENT EXECUTIONS =====")

    for agent in ticket["agent_executions"]:
        print(
            agent["agent_name"],
            "| Provider:", agent["provider"],
            "| Fallback:", agent["fallback_used"],
        )

    assert len(ticket["agent_executions"]) == 2

    print("\n===== BUSINESS DECISION =====")

    print("Priority:", ticket["decision"]["final_priority"])
    print(
        "Human approval:",
        ticket["decision"]["human_approval_required"],
    )
    print(
        "Automation allowed:",
        ticket["decision"]["automation_allowed"],
    )

    assert ticket["decision"]["human_approval_required"] is True
    assert ticket["decision"]["automation_allowed"] is False

    print("\n===== COMMUNICATION =====")

    for log in ticket["communication_logs"]:
        print("Approval:", log["approval_status"])
        print("Sending:", log["sending_status"])

        assert log["sending_status"] == "not_sent"

    print("\n===== DATABASE TABLE COUNTS =====")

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

    print("\nAPI TICKET DATABASE VERIFICATION PASSED!")

    await close_db()


if __name__ == "__main__":
    asyncio.run(main())
