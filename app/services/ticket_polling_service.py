from typing import Set, List, Dict, Any
from loguru import logger
from app.services.ticket_service import TicketService

class TicketPollingService:
    """
    Service responsible for periodic polling of ClickBank tickets.
    Uses in-memory state for simple deduplication.
    """
    def __init__(self, ticket_service: TicketService):
        self.ticket_service = ticket_service
        # Simple in-memory state to track processed ticket IDs
        self._processed_ticket_ids: Set[str] = set()

    async def poll_open_tickets(self) -> List[Dict[str, Any]]:
        """
        Fetches open tickets, logs new ones, and returns them for further processing.
        """
        logger.info("Polling for new open tickets...")
        
        try:
            all_open_tickets = await self.ticket_service.get_all_open_tickets()
            new_tickets = []

            for ticket in all_open_tickets:
                ticket_id = str(ticket.get("ticketId"))
                
                if ticket_id not in self._processed_ticket_ids:
                    logger.success(f"New ticket detected: {ticket_id}")
                    new_tickets.append(ticket)
                    # Mark as processed in-memory
                    self._processed_ticket_ids.add(ticket_id)
                else:
                    logger.debug(f"Skipping already processed ticket: {ticket_id}")

            if not new_tickets:
                logger.info("No new tickets found during this poll.")
            else:
                logger.info(f"Found {len(new_tickets)} new tickets for processing.")

            return new_tickets

        except Exception as e:
            logger.error(f"Error during ticket polling: {str(e)}")
            return []

    def get_processed_count(self) -> int:
        """Returns the total number of unique tickets processed so far."""
        return len(self._processed_ticket_ids)
