
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class SupportTicket(Base):
    __tablename__ = "support_tickets"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    ticket_id: Mapped[str] = mapped_column(
        String(50), unique=True, index=True, nullable=False
    )

    customer_name: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    customer_email: Mapped[str] = mapped_column(
        String(255), nullable=False, index=True
    )

    subject: Mapped[str] = mapped_column(
        String(500), nullable=False
    )

    message: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    source: Mapped[str] = mapped_column(
        String(50), nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(50), default="processed", nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )

    agent_executions: Mapped[list["AgentExecution"]] = relationship(
        back_populates="ticket",
        cascade="all, delete-orphan",
    )

    decision: Mapped["SupportDecision | None"] = relationship(
        back_populates="ticket",
        cascade="all, delete-orphan",
        uselist=False,
    )

    communication_logs: Mapped[list["CommunicationLog"]] = relationship(
        back_populates="ticket",
        cascade="all, delete-orphan",
    )


class AgentExecution(Base):
    __tablename__ = "agent_executions"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    ticket_id: Mapped[int] = mapped_column(
        ForeignKey("support_tickets.id"),
        nullable=False,
        index=True,
    )

    agent_name: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    provider: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    output: Mapped[dict] = mapped_column(
        JSON, nullable=False
    )

    fallback_used: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )

    execution_status: Mapped[str] = mapped_column(
        String(50), default="completed", nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    ticket: Mapped["SupportTicket"] = relationship(
        back_populates="agent_executions"
    )


class SupportDecision(Base):
    __tablename__ = "support_decisions"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    ticket_id: Mapped[int] = mapped_column(
        ForeignKey("support_tickets.id"),
        unique=True,
        nullable=False,
        index=True,
    )

    final_priority: Mapped[str] = mapped_column(
        String(50), nullable=False
    )

    human_approval_required: Mapped[bool] = mapped_column(
        Boolean, nullable=False
    )

    automation_allowed: Mapped[bool] = mapped_column(
        Boolean, nullable=False
    )

    approval_reasons: Mapped[list] = mapped_column(
        JSON, nullable=False
    )

    quality_status: Mapped[str] = mapped_column(
        String(50), nullable=False
    )

    quality_issues: Mapped[list] = mapped_column(
        JSON, nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    ticket: Mapped["SupportTicket"] = relationship(
        back_populates="decision"
    )


class CommunicationLog(Base):
    __tablename__ = "communication_logs"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    ticket_id: Mapped[int] = mapped_column(
        ForeignKey("support_tickets.id"),
        nullable=False,
        index=True,
    )

    response_draft: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    approval_status: Mapped[str] = mapped_column(
        String(50), nullable=False
    )

    sending_status: Mapped[str] = mapped_column(
        String(50), default="not_sent", nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    ticket: Mapped["SupportTicket"] = relationship(
        back_populates="communication_logs"
    )

class ApprovalRecord(Base):
    __tablename__ = "approval_records"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    ticket_id: Mapped[int] = mapped_column(
        ForeignKey("support_tickets.id"),
        nullable=False,
        unique=True,
        index=True,
    )

    reviewer_email: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    decision: Mapped[str] = mapped_column(
        String(20), nullable=False
    )

    reviewer_comment: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    decided_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )

    ticket: Mapped["SupportTicket"] = relationship()