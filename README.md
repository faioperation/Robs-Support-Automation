# ClickBank Support Automation

AI-powered, rule-based automation system for handling ClickBank refund workflows safely using Instant Notification Service (INS).

---

## Overview

This project implements a **production-grade automation pipeline** for ClickBank refund processing. It leverages a multi-layer decision engine that combines AI intent analysis with deterministic rules to ensure financial operations are handled with maximum precision and zero unintended side-effects.

The system is designed to consume real-time webhook events via ClickBank's INS, reducing manual overhead while maintaining strict control over refund execution.

---

## INS-Based System Flow

- INS Webhook  
- Normalize Event  
- AI Intent Analysis  
- Rule Engine Evaluation  
- Decision Router  
- Guarded Refund Execution (mocked)

---

## Safety Guarantees

- **Guarded & Deterministic**: Refund execution is guarded and follows deterministic business logic.
- **Idempotent**: Integrated safety checks ensure the same receipt/transaction can never be processed or refunded twice.
- **Mocked by Default**: Refund execution is MOCKED by default; no real ClickBank financial calls are made without explicit enablement.
- **Zero Side-Effects**: No external side-effects occur without explicit configuration and rule-based approval.

---

## Out of Scope (Intentional)

The following features are intentionally out of scope as part of a deliberate design strategy:

- **Ticket Polling**: Not supported by ClickBank; the system relies exclusively on INS for data accuracy.
- **Chatwoot / UI Automation**: The system is designed as a headless backend service; direct UI interaction is not part of this automation layer.
- **Real Refund Execution**: Real API calls are disabled by default as a safety measure.

---

## Tech Stack

- **Backend**: FastAPI (Python 3.11+)
- **AI**: OpenAI API
- **Monitoring**: Loguru (Structured Logging)
- **Schema**: Pydantic v2
- **Persistence**: In-memory idempotency cache (Session-based)

---

## Project Structure

```text
clickbank-support-automation/
├── app/
│   ├── ai/                 # Intent analysis and response logic
│   ├── rules/              # Deterministic refund/escalation rules
│   ├── services/           # Orchestration layer (DecisionRouter, RefundExecution)
│   ├── integrations/       # ClickBank API client
│   ├── core/               # Configuration and event infrastructure
│   └── worker.py           # Main background automation loop
├── requirements.txt
├── .env.example
└── README.md
```

---

## Setup

```bash
# Initialize environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

1. Create a `.env` file from `.env.example`.
2. Configure `OPENAI_API_KEY` and `CLICKBANK_API_KEY`.

---

## Running the Automation

To start the background worker loop:

```bash
python -m app.worker
```

This starts the continuous monitoring loop for events received via the INS webhook endpoint.
