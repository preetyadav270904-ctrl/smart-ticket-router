import sqlite3
from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager

from app.config import settings
from app.models import TicketInput, TicketResponse
from app.database import init_db, save_ticket, get_db_connection
from app.router_engine import classify_and_route_ticket
from app.middleware import log_classification_metric


@asynccontextmanager
async def lifespan(app: FastAPI):
    # App startup sequence
    init_db()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="Enterprise LLM Ticket Routing Gateway with Custom Drift Logging Middleware",
    lifespan=lifespan
)


@app.get("/")
def read_root():
    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "model": settings.GROQ_MODEL
    }


@app.post("/tickets/classify", response_model=TicketResponse)
def handle_ticket_classification(ticket: TicketInput):
    """Routes an incoming customer support ticket through the Groq LLM router."""
    try:
        classification, processing_time = classify_and_route_ticket(ticket)
        ticket_id = save_ticket(
            customer_id=ticket.customer_id,
            subject=ticket.subject,
            classification=classification,
            processing_time_ms=processing_time
        )

        # Log metric for intent drift analysis
        log_classification_metric(
            customer_id=ticket.customer_id,
            category=classification.category.value,
            confidence_score=classification.confidence_score,
            processing_time_ms=processing_time
        )

        return TicketResponse(
            ticket_id=ticket_id,
            customer_id=ticket.customer_id,
            subject=ticket.subject,
            classification=classification,
            processing_time_ms=processing_time
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/metrics/drift")
def get_drift_metrics():
    """Queries SQLite to calculate overall confidence metrics, intent distributions,

    and flags potential prompt drift.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) as total FROM tickets")
        total_tickets = cursor.fetchone()["total"]

        if total_tickets == 0:
            return {"status": "No data available yet"}

        cursor.execute("SELECT AVG(confidence_score) as avg_conf, AVG(processing_time_ms) as avg_latency FROM tickets")
        averages = cursor.fetchone()

        cursor.execute("SELECT COUNT(*) as low_conf FROM tickets WHERE confidence_score < 0.70")
        low_confidence_count = cursor.fetchone()["low_conf"]

        cursor.execute("SELECT category, COUNT(*) as count FROM tickets GROUP BY category")
        category_counts = {row["category"]: row["count"] for row in cursor.fetchall()}

        low_confidence_rate = round((low_confidence_count / total_tickets) * 100, 2)

        return {
            "total_tickets_processed": total_tickets,
            "average_confidence_score": round(averages["avg_conf"], 4),
            "average_latency_ms": round(averages["avg_latency"], 2),
            "low_confidence_rate_percentage": low_confidence_rate,
            "drift_warning_flag": low_confidence_rate > 15.0,
            "category_distribution": category_counts
        }
