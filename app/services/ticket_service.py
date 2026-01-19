from typing import List, Dict, Any
from loguru import logger
from app.integrations.clickbank.client import ClickBankClient

class TicketService:
    """
    Service layer for managing ClickBank tickets.
    """
    def __init__(self, clickbank_client: ClickBankClient):
        self.clickbank_client = clickbank_client

    async def get_all_open_tickets(self) -> List[Dict[str, Any]]:
        """
        Retrieves all open tickets and performs business logic if needed.
        """
        logger.info("Service: Retrieving all open tickets")
        tickets = await self.clickbank_client.list_open_tickets()
        
        # Example business logic: filter or transform tickets
        logger.info(f"Service: Successfully retrieved {len(tickets)} tickets")
        return tickets

# Example Usage (not for execution)
# async def example_usage():
#     client = ClickBankClient()
#     service = TicketService(clickbank_client=client)
#     open_tickets = await service.get_all_open_tickets()
#     print(open_tickets)
