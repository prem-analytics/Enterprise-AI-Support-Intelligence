
import secrets
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from backend.app.config import settings
from backend.app.schemas import CustomerEnquiry

from backend.app.providers.ollama_provider import OllamaProvider
from backend.app.providers.groq_provider import GroqProvider
from backend.app.providers.provider_manager import ProviderManager

from backend.app.orchestrator import SupportOrchestrator

# Database imports
from backend.app.database.database import (
    init_db,
    close_db,
)

from backend.app.database import models as database_models

from backend.app.database.repository import (
    SupportRepository,
)


logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)

class ApprovalRequest(BaseModel):
    reviewer_email: str
    decision: str
    reviewer_comment: str | None = Field(
        default=None,
        max_length=2000,
    )

# Initialize and close the database with the FastAPI lifecycle.
@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Initializing SQLite database.")

    await init_db()

    logger.info("SQLite database initialized successfully.")

    yield

    logger.info("Closing SQLite database connections.")

    await close_db()


app = FastAPI(
    title="Enterprise AI Support Intelligence",
    description=(
        "Multi-agent customer support intelligence "
        "and resolution API"
    ),
    version="1.0.0",
    lifespan=lifespan,
)


# Initialize providers.
providers = {
    "ollama": OllamaProvider(
        base_url=settings.OLLAMA_BASE_URL,
        model=settings.OLLAMA_MODEL,
    ),

    "groq": GroqProvider(
        api_key=settings.GROQ_API_KEY or "",
        model=settings.GROQ_MODEL,
    ),
}


# Initialize provider manager.
provider_manager = ProviderManager(
    providers=providers,
    fallback_enabled=True,
    fallback_provider="ollama",
)


# Initialize the original two-agent orchestrator.
orchestrator = SupportOrchestrator(
    provider_manager=provider_manager,
)


def verify_api_key(x_api_key: str | None):

    expected_key = settings.SUPPORT_API_KEY

    if not expected_key:
        raise HTTPException(
            status_code=503,
            detail="API authentication is not configured.",
        )

    if not x_api_key or not secrets.compare_digest(
        x_api_key,
        expected_key,
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API key.",
        )


@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "application": "Enterprise AI Support Intelligence",
        "version": "1.0.0",
    }


@app.post("/process")
async def process_customer_enquiry(
    enquiry: CustomerEnquiry,
    x_api_key: str | None = Header(default=None),
):

    verify_api_key(x_api_key)

    try:

        logger.info(
            "Processing customer enquiry. Source=%s",
            enquiry.source,
        )

        # STEP 1:
        # Run the existing synchronous AI orchestrator
        # in a worker thread.
        result = await run_in_threadpool(
            orchestrator.process_enquiry,
            enquiry,
        )

        # STEP 2:
        # Persist the complete processing result in SQLite.
        database_result = (
            await SupportRepository.save_processing_result(
                result
            )
        )

        # STEP 3:
        # Add the generated ticket reference to the API response.
        result["ticket"] = {
            "ticket_id": database_result["ticket_id"],
            "database_status": database_result["database_status"],
        }

        logger.info(
            "Customer enquiry processed and saved. Ticket ID=%s",
            database_result["ticket_id"],
        )

        return result

    except Exception:

        logger.exception(
            "Customer enquiry processing or database save failed."
        )

        raise HTTPException(
            status_code=502,
            detail=(
                "The support processing service could not "
                "complete and save this enquiry. No customer "
                "response has been sent."
            ),
        )

@app.get("/tickets/{ticket_id}")
async def get_support_ticket(
    ticket_id: str,
    x_api_key: str | None = Header(default=None),
):

    verify_api_key(x_api_key)

    try:
        ticket = await SupportRepository.get_ticket_by_ticket_id(
            ticket_id
        )

        if ticket is None:
            raise HTTPException(
                status_code=404,
                detail="Support ticket not found.",
            )

        return {
            "status": "success",
            "ticket": ticket,
        }

    except HTTPException:
        raise

    except Exception:
        logger.exception(
            "Failed to retrieve ticket. Ticket ID=%s",
            ticket_id,
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve the support ticket.",
        )

@app.post("/tickets/{ticket_id}/approval")
async def approve_support_ticket(
    ticket_id: str,
    request: ApprovalRequest,
    x_api_key: str | None = Header(default=None),
):
    verify_api_key(x_api_key)

    configured_reviewer = settings.APPROVAL_REVIEWER_EMAIL

    if not configured_reviewer:
        raise HTTPException(
            status_code=503,
            detail="Approval reviewer is not configured.",
        )

    if (
        request.reviewer_email.strip().lower()
        != configured_reviewer.strip().lower()
    ):
        raise HTTPException(
            status_code=403,
            detail="Reviewer is not authorized.",
        )

    decision = request.decision.strip().lower()

    if decision not in {"approved", "rejected"}:
        raise HTTPException(
            status_code=422,
            detail="Decision must be approved or rejected.",
        )

    try:
        result = await SupportRepository.record_human_approval(
            ticket_id=ticket_id,
            reviewer_email=configured_reviewer,
            decision=decision,
            reviewer_comment=request.reviewer_comment,
        )

        logger.info(
            "Human decision recorded. Ticket ID=%s Decision=%s",
            ticket_id,
            decision,
        )

        return {
            "status": "success",
            "approval": result,
        }

    except LookupError:
        raise HTTPException(
            status_code=404,
            detail="Support ticket not found.",
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        )

    except Exception:
        logger.exception(
            "Failed to record human decision. Ticket ID=%s",
            ticket_id,
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to record the approval decision.",
        )

