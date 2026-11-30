
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import IntegrityError

from backend.app.database.database import AsyncSessionLocal
from backend.app.database.models import (
    SupportTicket,
    AgentExecution,
    SupportDecision,
    CommunicationLog,
    ApprovalRecord,
)


class SupportRepository:

    @staticmethod
    async def save_processing_result(result: dict) -> dict:
        """
        Save one complete two-agent processing result.

        All four table records are saved in one transaction.
        No customer message is sent by this repository.
        """

        enquiry = result["customer_enquiry"]
        agent1 = result["agent_1"]
        agent2 = result["agent_2"]
        decision = result["business_decision"]
        communication = result["communication"]
        quality = result.get("quality_validation") or {}

        ticket_id = (
            f"TKT-{datetime.now(timezone.utc):%Y%m%d}-"
            f"{uuid4().hex[:8].upper()}"
        )

        async with AsyncSessionLocal() as session:

            async with session.begin():

                # 1. Save the original customer enquiry.
                ticket = SupportTicket(
                    ticket_id=ticket_id,
                    customer_name=enquiry["customer_name"],
                    customer_email=enquiry["customer_email"],
                    subject=enquiry["subject"],
                    message=enquiry["message"],
                    source=enquiry["source"],
                    status=communication.get(
                        "message_status", "processed"
                    ),
                )

                session.add(ticket)

                # Generate the database ticket primary key.
                await session.flush()

                # 2. Save Agent 1 execution.
                session.add(
                    AgentExecution(
                        ticket_id=ticket.id,
                        agent_name="customer_intelligence",
                        provider=agent1["provider"],
                        output=agent1["analysis"],
                        fallback_used=agent1["fallback_used"],
                        execution_status="completed",
                    )
                )

                # 3. Save Agent 2 execution.
                session.add(
                    AgentExecution(
                        ticket_id=ticket.id,
                        agent_name="resolution_strategy",
                        provider=agent2["provider"],
                        output=agent2["resolution"],
                        fallback_used=agent2["fallback_used"],
                        execution_status="completed",
                    )
                )

                # 4. Save the final business and quality decisions.
                session.add(
                    SupportDecision(
                        ticket_id=ticket.id,
                        final_priority=decision["final_priority"],
                        human_approval_required=decision[
                            "human_approval_required"
                        ],
                        automation_allowed=decision[
                            "automation_allowed"
                        ],
                        approval_reasons=decision["approval_reasons"],
                        quality_status=quality.get(
                            "quality_status", "not_performed"
                        ),
                        quality_issues=quality.get("issues", []),
                    )
                )

                # 5. Save the response draft and communication status.
                approval_status = (
                    "pending_human_approval"
                    if communication["approval_required"]
                    else "not_required"
                )

                session.add(
                    CommunicationLog(
                        ticket_id=ticket.id,
                        response_draft=agent2["resolution"][
                            "response_draft"
                        ],
                        approval_status=approval_status,

                        # This application has not sent the message.
                        sending_status="not_sent",
                    )
                )

                database_ticket_id = ticket.id

            # Transaction has committed successfully.
            return {
                "ticket_id": ticket_id,
                "database_id": database_ticket_id,
                "database_status": "saved",
            }

    @staticmethod
    async def get_ticket_by_ticket_id(ticket_id: str) -> dict | None:
        """
        Retrieve a ticket and its related records.
        """

        async with AsyncSessionLocal() as session:

            statement = (
    		select(SupportTicket)
    		.options(
        	    selectinload(SupportTicket.agent_executions),
                    selectinload(SupportTicket.decision),
                    selectinload(SupportTicket.communication_logs),
                )
                .where(SupportTicket.ticket_id == ticket_id)
            )

            result = await session.execute(statement)
            ticket = result.scalar_one_or_none()

            if ticket is None:
                return None

            return {
                "ticket_id": ticket.ticket_id,
                "customer_name": ticket.customer_name,
                "customer_email": ticket.customer_email,
                "subject": ticket.subject,
                "message": ticket.message,
                "source": ticket.source,
                "status": ticket.status,
                "agent_executions": [
                    {
                        "agent_name": item.agent_name,
                        "provider": item.provider,
                        "output": item.output,
                        "fallback_used": item.fallback_used,
                    }
                    for item in ticket.agent_executions
                ],
                "decision": (
                    {
                        "final_priority": ticket.decision.final_priority,
                        "human_approval_required": (
                            ticket.decision.human_approval_required
                        ),
                        "automation_allowed": (
                            ticket.decision.automation_allowed
                        ),
                        "approval_reasons": (
                            ticket.decision.approval_reasons
                        ),
                        "quality_status": (
                            ticket.decision.quality_status
                        ),
                        "quality_issues": (
                            ticket.decision.quality_issues
                        ),
                    }
                    if ticket.decision else None
                ),
                "communication_logs": [
                    {
                        "response_draft": item.response_draft,
                        "approval_status": item.approval_status,
                        "sending_status": item.sending_status,
                    }
                    for item in ticket.communication_logs
                ],
            }
    
    @staticmethod
    async def record_human_approval(
        ticket_id: str,
        reviewer_email: str,
        decision: str,
        reviewer_comment: str | None = None,
    ) -> dict:
        """
        Record an authorized human approval or rejection.

        Only tickets currently awaiting human approval
        can receive a decision.
        """

        normalized_decision = decision.strip().lower()

        if normalized_decision not in {"approved", "rejected"}:
            raise ValueError("Decision must be approved or rejected.")

        reviewer_email = reviewer_email.strip().lower()

        try:
            async with AsyncSessionLocal() as session:
                async with session.begin():

                    statement = (
                        select(SupportTicket)
                        .options(
                            selectinload(SupportTicket.decision)
                        )
                        .where(SupportTicket.ticket_id == ticket_id)
                    )

                    result = await session.execute(statement)
                    ticket = result.scalar_one_or_none()

                    if ticket is None:
                        raise LookupError("Support ticket not found.")

                    if (
                        ticket.decision is None
                        or not ticket.decision.human_approval_required
                    ):
                        raise ValueError(
                            "This ticket does not require human approval."
                        )

                    communication_statement = (
                        select(CommunicationLog)
                        .where(
                            CommunicationLog.ticket_id == ticket.id
                        )
                        .order_by(CommunicationLog.id.desc())
                        .limit(1)
                    )

                    communication_result = await session.execute(
                        communication_statement
                    )
                    communication = (
                        communication_result.scalar_one_or_none()
                    )

                    if (
                        communication is None
                        or communication.approval_status
                        != "pending_human_approval"
                    ):
                        raise ValueError(
                            "Ticket is not awaiting human approval "
                            "or a decision has already been recorded."
                        )

                    approval = ApprovalRecord(
                        ticket_id=ticket.id,
                        reviewer_email=reviewer_email,
                        decision=normalized_decision,
                        reviewer_comment=reviewer_comment,
                    )

                    session.add(approval)

                    communication.approval_status = normalized_decision

                    ticket.status = (
                        "human_approved"
                        if normalized_decision == "approved"
                        else "human_rejected"
                    )

                    await session.flush()

                    response = {
                        "ticket_id": ticket.ticket_id,
                        "reviewer_email": reviewer_email,
                        "decision": normalized_decision,
                        "approval_status": communication.approval_status,
                        "ticket_status": ticket.status,
                    }

            return response

        except IntegrityError:
            raise ValueError(
                "A decision has already been recorded for this ticket."
            )

