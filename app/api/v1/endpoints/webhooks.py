from fastapi import APIRouter, Request, BackgroundTasks
from pydantic import BaseModel
from typing import Dict, Any, Optional
from loguru import logger
from app.core.events import ins_queue

router = APIRouter()

class ClickBankINS(BaseModel):
    # Minimal validation as per requirements
    transactionType: str
    receipt: str
    # Other fields can be captured in a generic dict
    # Note: Real ClickBank INS has many more fields
    # but for Step 1 we focus on these two essentials for normalization.

class NormalizedEvent(BaseModel):
    source: str = "CLICKBANK_INS"
    event_type: str
    receipt_id: str
    raw_payload: Dict[str, Any]

async def process_ins_event(event: NormalizedEvent):
    """
    Downstream processing: Push to the global INS queue.
    """
    logger.info(f"Enqueuing INS event for worker processing: Receipt={event.receipt_id}")
    await ins_queue.put(event.model_dump())
    logger.debug(f"Event {event.receipt_id} placed in queue.")

@router.post("/clickbank/ins")
async def clickbank_ins_webhook(
    request: Request,
    background_tasks: BackgroundTasks
):
    """
    ClickBank INS Webhook Endpoint.
    Validates, normalizes, and logs events.
    Returns 200 immediately.
    """
    # 1. Accept raw payload
    try:
        raw_payload = await request.json()
    except Exception:
        # ClickBank might send form-encoded in some versions, 
        # but modern integrations often use JSON. 
        # For minimal Step 1, we expect JSON or try to get it.
        body = await request.body()
        logger.error(f"Failed to parse INS payload as JSON. Raw body: {body.decode()}")
        return {"status": "error", "message": "Invalid payload format"}

    # 2. Log full payload safely
    logger.info(f"INS received: {raw_payload}")

    # 3. Validate required fields
    event_type = raw_payload.get("transactionType")
    receipt_id = raw_payload.get("receipt")

    if not event_type or not receipt_id:
        logger.warning(f"INS validation failed: Missing required fields. event_type={event_type}, receipt_id={receipt_id}")
        return {"status": "error", "message": "Missing required fields"}

    logger.info(f"Event type detected: {event_type}")
    logger.info(f"Receipt ID extracted: {receipt_id}")

    # 4. Normalize the INS payload
    normalized_event = NormalizedEvent(
        event_type=event_type,
        receipt_id=receipt_id,
        raw_payload=raw_payload
    )

    # 5. Hand off successfully (Log only for Step 1)
    # Using background tasks to ensure 200 is returned immediately
    background_tasks.add_task(process_ins_event, normalized_event)
    logger.info("Event handed off successfully to background processor.")

    # 6. Immediately return HTTP 200
    return {"status": "ok", "message": "INS received and enqueued"}
