import os
import json
import logging
from datetime import datetime
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from app.config import settings

# Ensure logs directory exists
os.makedirs(os.path.dirname(settings.LOG_FILE_PATH), exist_ok=True)

# Configure custom JSON logger for drift analysis
logger = logging.getLogger("DriftLogger")
logger.setLevel(logging.INFO)
file_handler = logging.FileHandler(settings.LOG_FILE_PATH)
file_handler.setFormatter(logging.Formatter("%(message)s"))
logger.addHandler(file_handler)


class ClassificationLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)

        # Only process logs for ticket classification endpoint
        if request.url.path == "/tickets/classify" and response.status_code == 200:
            # Note: Detailed payload logging takes place in endpoint logic
            pass

        return response


def log_classification_metric(customer_id: str, category: str, confidence_score: float, processing_time_ms: float):
    """Appends a structured JSON log line to monitor classification drift."""
    log_entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "customer_id": customer_id,
        "category": category,
        "confidence_score": confidence_score,
        "processing_time_ms": processing_time_ms,
        "low_confidence_flag": confidence_score < 0.70
    }
    logger.info(json.dumps(log_entry))
