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

            # Wait before next poll
            logger.info("Polling cycle complete. Waiting 60 seconds...")
            await asyncio.sleep(60)

        except Exception as e:
            logger.error(f"Error in worker loop: {str(e)}")
            await asyncio.sleep(10) # Wait a bit before retrying on error

if __name__ == "__main__":
    asyncio.run(main())
