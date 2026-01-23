import asyncio
from loguru import logger

from app.core.config import settings
from app.core.logging import setup_logging
from app.integrations.clickbank.client import ClickBankClient
from app.integrations.chatwoot.client import ChatwootClient
from app.ai.analyzer import TicketAnalyzer
from app.ai.responder import TicketResponder
from app.rules.refund_rules import RefundRuleEngine
from app.rules.escalation_rules import EscalationRuleEngine
from app.services.ticket_service import TicketService
from app.services.ticket_polling_service import TicketPollingService
from app.services.ticket_processor import TicketProcessor
from app.services.chatwoot_action_service import ChatwootActionService
from app.services.refund_execution_service import RefundExecutionService
from app.services.decision_router import DecisionRouter
from app.services.chatwoot_storage import ChatwootStorage
from app.services.chatwoot_bootstrap_service import ChatwootBootstrapService
from app.core.events import ins_queue

async def main():
    """
    Main background process that connects all services.
    """
    # 1. Setup Logging
    setup_logging()
    logger.info(f"Starting {settings.PROJECT_NAME} Worker Loop...")

    # 2. Initialize Clients
    cb_client = ClickBankClient()
    cw_client = ChatwootClient()

    # 3. Initialize AI Layer
    analyzer = TicketAnalyzer()
    responder = TicketResponder()

    # 4. Initialize Rule Engines
    refund_engine = RefundRuleEngine()
    escalation_engine = EscalationRuleEngine()

    # 5. Initialize Services
    ticket_service = TicketService(clickbank_client=cb_client)
    polling_service = TicketPollingService(ticket_service=ticket_service)
    
    processor = TicketProcessor(
        analyzer=analyzer,
        responder=responder,
        refund_engine=refund_engine,
        escalation_engine=escalation_engine
    )
    
    chatwoot_service = ChatwootActionService(chatwoot_client=cw_client)
    refund_service = RefundExecutionService(clickbank_client=cb_client)
    decision_router = DecisionRouter()
    
    # 5.1 Chatwoot Foundation (Phase 2A)
    cw_storage = ChatwootStorage()
    cw_bootstrap = ChatwootBootstrapService(chatwoot_client=cw_client, storage=cw_storage)

    # 6. Main Loop
    while True:
        try:
            # Poll for new tickets
            new_tickets = await polling_service.poll_open_tickets()
            
            for raw_ticket in new_tickets:
                # Note: In a real system, raw_ticket text would come from ClickBank notes
                # For this prototype, we'll assign some mock text if it's missing
                if not raw_ticket.get("text"):
                    raw_ticket["text"] = "Sample ticket text for processing."
                
                # Process ticket (AI + Rules)
                processor_output = await processor.process_ticket(raw_ticket)
                
                # Execute Chatwoot Actions (Respond/Escalate)
                await chatwoot_service.execute_action(processor_output)
                
                # Execute Refund if applicable
                if processor_output.get("action") == "REFUND_PENDING_APPROVAL":
                    # In this version, we execute immediately if allowed
                    await refund_service.execute_refund_workflow(processor_output)

            # 6.2 Process INS Events from Queue (Step 2 Integration)
            while not ins_queue.empty():
                ins_event = await ins_queue.get()
                receipt_id = ins_event.get("receipt_id", "UNKNOWN")
                logger.info(f"Worker processing INS event from queue: {receipt_id}")
                
                # Process INS event (Step 2/3A: Log only, no actions)
                ins_output = await processor.process_ins_event(ins_event)
                logger.success(f"INS event {receipt_id} processed successfully. Base Action: {ins_output.get('action')}")
                
                # 6.3 Decision Routing (Step 3A Integration)
                routed_decision = decision_router.route(ins_output)
                logger.success(f"Final Routed Decision for {receipt_id}: {routed_decision['router_decision']}")

                # 6.4 Chatwoot Foundation (Phase 2A & 2B Integration)
                if settings.CHATWOOT_ENABLED:
                    logger.info(f"Chatwoot enabled. Linking INS event {receipt_id}...")
                    conv_id = await cw_bootstrap.bootstrap_conversation(
                        receipt_id=receipt_id,
                        payload=ins_event.get("raw_payload", {})
                    )
                    if conv_id:
                        # 6.4.1 Phase 2A: Internal audit note (Private)
                        audit_note = (
                            f"🔔 [INS EVENT] {ins_event.get('event_type')}\n"
                            f"Receipt: {receipt_id}\n"
                            f"Router Decision: {routed_decision['router_decision']}\n"
                            f"Timestamp: {routed_decision['timestamp']}"
                        )
                        await cw_client.add_internal_note(str(conv_id), audit_note)
                        logger.success(f"Posted internal audit note to Chatwoot conversation {conv_id}")

                        # 6.4.2 Phase 2B: Controlled Public AI Reply
                        reply_result = await chatwoot_service.send_public_reply_if_safe(
                            processor_output=ins_output,
                            router_decision=routed_decision["router_decision"],
                            conversation_id=conv_id
                        )

                        # 6.4.3 Phase 2C: Human Handoff & Trust UX
                        await chatwoot_service.post_trust_ux_notes(
                            processor_output=ins_output,
                            router_decision=routed_decision["router_decision"],
                            conversation_id=conv_id,
                            public_reply_sent=(reply_result["status"] == "SUCCESS")
                        )

                # 6.5 Guarded Refund Execution (Step 3B Integration)
                # Execute refund only if router suggests QUEUE_REFUND
                execution_result = await refund_service.execute_refund_if_allowed(
                    processor_output=ins_output,
                    router_decision=routed_decision["router_decision"]
                )
                
                if execution_result["status"] == "SUCCESS":
                    logger.success(f"Automation loop completed for INS event {receipt_id}")
                else:
                    logger.info(f"Automation execution for INS event {receipt_id}: {execution_result.get('reason', 'Skipped')}")
                
                ins_queue.task_done()

            # Wait before next poll
            logger.info("Polling cycle complete. Waiting 60 seconds...")
            await asyncio.sleep(60)

        except Exception as e:
            logger.error(f"Error in worker loop: {str(e)}")
            await asyncio.sleep(10) # Wait a bit before retrying on error

if __name__ == "__main__":
    asyncio.run(main())
