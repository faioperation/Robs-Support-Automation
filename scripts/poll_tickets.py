import asyncio
import sys
import os

# Add the project root to sys.path to allow imports from app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.ticket_service import TicketService
from app.services.ticket_polling_service import TicketPollingService
from app.integrations.clickbank.client import ClickBankClient
from app.core.logging import setup_logging
from loguru import logger

async def run_manual_poll():
    """
    Manually triggers the polling logic once.
    """
    setup_logging()
    logger.info("Starting manual ticket poll...")

    # Initialize dependencies
    client = ClickBankClient()
    ticket_service = TicketService(clickbank_client=client)
    polling_service = TicketPollingService(ticket_service=ticket_service)

    # Perform first poll
    logger.info("--- Execution 1 ---")
    new_tickets = await polling_service.poll_open_tickets()
    logger.info(f"Execution 1 finished. New tickets: {[t.get('ticketId') for t in new_tickets]}")

    # Perform second poll immediately to demonstrate deduplication
    logger.info("--- Execution 2 (Deduplication Check) ---")
    new_tickets_again = await polling_service.poll_open_tickets()
    logger.info(f"Execution 2 finished. New tickets: {[t.get('ticketId') for t in new_tickets_again]}")

    logger.info(f"Total processed in this session: {polling_service.get_processed_count()}")

if __name__ == "__main__":
    asyncio.run(run_manual_poll())
