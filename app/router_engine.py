import json
import time
from groq import Groq
from app.config import settings
from app.models import TicketInput, ClassificationResult

# Initialize Groq Client
client = Groq(api_key=settings.GROQ_API_KEY)

SYSTEM_PROMPT = """You are an expert Enterprise Support Ticket Classifier and Automated Response Agent.
Your job is to analyze incoming customer support tickets, classify their intent accurately, rate their urgency, calculate a confidence score, and draft a helpful, professional auto-reply.

CATEGORIES ALLOWED:
1. "Billing": Payments, invoices, refunds, unauthorized charges, subscription updates.
2. "Technical Support": How-to questions, setup assistance, integration issues, general usage.
3. "Bug Report": System crashes, errors, missing features that were working, 500 status codes, UI glitches.
4. "Feature Request": New capabilities requested, enhancements, integrations not currently supported.
5. "General Inquiry": Anything else not matching above.

URGENCY LEVELS ALLOWED:
- "Low": Minor questions, low business impact.
- "Medium": Standard feature requests, non-blocking glitches.
- "High": Billing discrepancies, persistent technical issues affecting workflow.
- "Critical": System downtime, major data loss, security concerns, unauthorized payments.

CONFIDENCE SCORE RULES:
- Return a float between 0.00 and 1.00 based on explicit keyword alignment and lack of ambiguity.
- If ticket is vague, lower the score below 0.65.

CRITICAL REQUIREMENT: You MUST respond strictly with valid JSON. Do not include Markdown blocks (```json) or extra prose.

Strict Output JSON Structure:
{
  "category": "<Billing Bug Feature General Inquiry Report Request Support Technical |>",
  "urgency": "<Low Critical High Medium |>",
  "confidence_score": 0.95,
  "reasoning": "<Short rationale>",
  "detected_keywords": ["keyword1", "keyword2"],
  "auto_reply_draft": "<Empathetic draft response>"
}
"""


def classify_and_route_ticket(ticket: TicketInput) -> tuple[ClassificationResult, float]:
    """Processes a ticket through Groq Llama-3, enforces structured parsing,

    and returns (ClassificationResult, processing_time_ms).
    """
    user_prompt = f"""TICKET ANALYSIS REQUEST:
Customer ID: {ticket.customer_id}
Subject: {ticket.subject}
Description: {ticket.description}
"""

    start_time = time.perf_counter()

    try:
        response = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.1,  # Low temperature for deterministic classification
            response_format={"type": "json_object"}  # Forces Groq JSON mode
        )

        raw_content = response.choices[0].message.content
        processing_time_ms = round((time.perf_counter() - start_time) * 1000, 2)

        # Parse raw string into JSON and validate against Pydantic schema
        parsed_json = json.loads(raw_content)
        classification = ClassificationResult(**parsed_json)

        return classification, processing_time_ms

    except json.JSONDecodeError as e:
        # Fallback handling for invalid JSON payload
        processing_time_ms = round((time.perf_counter() - start_time) * 1000, 2)
        fallback = ClassificationResult(
            category="General Inquiry",
            urgency="Medium",
            confidence_score=0.0,
            reasoning=f"Failed to parse LLM response JSON: {str(e)}",
            detected_keywords=[],
            auto_reply_draft="Thank you for reaching out. A support agent will review your request shortly."
        )
        return fallback, processing_time_ms

    except Exception as e:
        raise RuntimeError(f"Groq Router Pipeline Error: {str(e)}")
    