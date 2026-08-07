# Smart Support Ticket Router & Auto-Responder

An enterprise-grade, low-latency Generative AI gateway and intent classification service built with **FastAPI**, **Groq Llama-3.3-70B**, **Pydantic v2**, and **SQLite**.

The system dynamically categorizes incoming support tickets (Billing, Tech Support, Bug Reports, Feature Requests), assesses urgency, outputs structured JSON with zero-shot confidence scoring, and drafts empathetic customer auto-replies—all in under 1 second. It features custom logging middleware and SQLite analytical tracking to detect **intent and prompt drift** in production.

---

## Architecture Overview & System Flow

```mermaid
sequenceDiagram
    autonumber
    actor Client as Customer / Support UI
    participant API as FastAPI Gateway
    participant MW as Custom Logging Middleware
    participant Groq as Groq Llama-3.3-70B API
    participant DB as SQLite Database
    participant Log as classification.log

    Client->>API: POST /tickets/classify
    API->>MW: Intercept Request
    MW->>Groq: Send Prompt with Pydantic JSON Schema
    Groq-->>MW: Return Structured JSON (Category, Urgency, Confidence, Reply)
    MW->>DB: Persist Ticket Record & Metrics
    MW->>Log: Append Structured Drift Metrics JSON
    MW-->>API: Return Ticket Response Payload
    API-->>Client: 200 OK (Classification & Drafted Response)

    Client->>API: GET /metrics/drift
    API->>DB: Query Aggregated Confidence & Latency
    DB-->>API: Metric Summary
    API-->>Client: Return Drift Alert Flag & Category Distribution
```

---

## Project Folder Structure

```
smart-ticket-router/
├── app/
│   ├── __init__.py
│   ├── main.py                  # FastAPI server & route handlers
│   ├── config.py                # Pydantic environment configuration
│   ├── database.py              # SQLite connection & table setup
│   ├── models.py                # Pydantic schemas (Input, LLM Output, Response)
│   ├── router_engine.py         # Groq LLM integration & JSON parsing engine
│   └── middleware.py            # Custom logging middleware for drift tracking
├── data/
│   └── tickets.db               # SQLite persistent database (git-ignored)
├── logs/
│   └── classification.log       # Analytical JSON log stream (git-ignored)
├── .env.example                 # Environment variable template
├── Dockerfile                   # Production container definition
├── docker-compose.yml           # Local orchestration setup
├── requirements.txt             # System dependencies
└── README.md                    # Project documentation & interview guide
```

---

## Quick Start & Setup

### Prerequisites

- Python 3.10+
- Groq API Key (Get a free key at [console.groq.com](https://console.groq.com))
- Docker & Docker Compose (Optional for containerization)

### 1. Environment Setup

Clone the repository and copy the `.env.example` file:

```bash
git clone https://github.com/your-username/smart-ticket-router.git
cd smart-ticket-router
cp .env.example .env
```

Open `.env` and add your `GROQ_API_KEY`.

### 2. Local Execution (System Python)

**macOS:**

```bash
pip3 install --break-system-packages -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Windows:**

```powershell
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

Access Interactive Swagger Documentation at: `http://127.0.0.1:8000/docs`

### 3. Containerized Execution (Docker)

```bash
docker-compose up --build -d
```

---

## API Endpoints Summary

| Method | Endpoint             | Description                                                              |
|--------|-----------------------|----------------------------------------------------------------------|
| GET    | `/`                   | System health check and model version metadata.                      |
| POST   | `/tickets/classify`   | Accepts ticket payload, classifies intent, generates auto-reply, and logs metrics. |
| GET    | `/metrics/drift`      | Aggregates confidence scores, average latency, and flags potential prompt drift. |

---

## Drift & Latency Monitoring

The system monitors two core operational failure modes in GenAI production:

- **Model Latency:** Groq Llama-3.3-70B delivers sub-second inference (~950ms average).
- **Intent/Prompt Drift:** Every incoming request logs confidence scores to `logs/classification.log`. If the percentage of requests falling below 0.70 confidence exceeds 15%, the `/metrics/drift` endpoint triggers `drift_warning_flag: true`, signalling the engineering team to refine system prompts or update few-shot examples.
