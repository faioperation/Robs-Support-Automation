# ClickBank Support Automation

AI-powered, rule-based automation system for handling ClickBank customer support and refund workflows safely at scale.

---

## Overview

This project implements a **production-ready automation pipeline** for ClickBank support tickets using a balanced architecture where:

- AI assists with understanding and communication
- Deterministic rules control refunds and escalation
- ClickBank remains the source of truth
- Human intervention is required only when necessary

The goal is to maximize automation while eliminating the risks of fully autonomous AI in financial operations.

---

## Core Features

- Automated polling of ClickBank support tickets
- AI-based intent detection (Refund / Support / Unknown)
- Professional “save-the-sale” response generation
- Deterministic refund eligibility evaluation
- Safe execution of partial and full refunds
- Automatic escalation for high-risk tickets
- Chatwoot integration for centralized inbox management
- End-to-end worker loop for continuous automation

---

## Architecture Principles

- Clean Architecture with strict separation of concerns
- AI does not make irreversible decisions
- Refunds are executed only through rule-based approval
- Physical return confirmation is mandatory when required
- Full observability through structured logging

---

## High-Level Workflow

1. Poll open tickets from ClickBank
2. Analyze customer intent using AI
3. Evaluate refund eligibility using deterministic rules
4. Generate customer-facing or internal responses
5. Send messages or notes via Chatwoot
6. Execute refunds safely through ClickBank API
7. Escalate to human agents when needed

---

## Tech Stack

- Backend: FastAPI (Python 3.11)
- AI: OpenAI API
- Ticket Source: ClickBank API
- Inbox: Chatwoot API
- HTTP Client: httpx (async)
- Configuration: pydantic-settings
- Logging: loguru

---

## Project Structure

```text
clickbank-support-automation/
├── app/
│   ├── ai/                 # AI intent analysis and responses
│   ├── rules/              # Refund and escalation rules
│   ├── services/           # Business logic and orchestration
│   ├── integrations/       # ClickBank and Chatwoot clients
│   ├── core/               # Configuration and logging
│   └── worker.py           # Main automation loop
├── scripts/                # Manual utilities
├── requirements.txt
├── .env.example
└── README.md

---

## Setup

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

Create a .env file from .env.example and configure the required API keys.

---

## Running the Automation

```bash
python -m app.worker

This starts the full automation lifecycle:
poll → analyze → decide → respond → refund → escalate.

---

## Safety Guarantees

- AI never executes refunds directly
- Refunds require explicit rule approval
- Duplicate refund execution is prevented
- Physical product refunds require verified return
- Aggressive or legally risky tickets are escalated automatically


