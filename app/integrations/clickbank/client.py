from typing import Any, Dict, List, Optional
import httpx
from loguru import logger
from app.core.config import settings

class ClickBankClient:
    """
    Client for interacting with ClickBank API.
    """
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        self.api_key = api_key or settings.CLICKBANK_API_KEY
        self.base_url = (base_url or settings.CLICKBANK_BASE_URL).rstrip("/")
        self.headers = {
            "Accept": "application/json",
            "Authorization": self.api_key,
        }

    async def _get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        logger.debug(f"Making GET request to ClickBank: {url}")
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    url, 
                    headers=self.headers, 
                    params=params,
                    timeout=30.0
                )
                response.raise_for_status()
                return response.json()
            except httpx.HTTPStatusError as e:
                logger.error(f"ClickBank API error: {e.response.status_code} - {e.response.text}")
                raise
            except Exception as e:
                logger.error(f"Unexpected error calling ClickBank API: {str(e)}")
                raise

    async def list_open_tickets(self) -> List[Dict[str, Any]]:
        """
        Lists all open tickets from ClickBank.
        Mock endpoint: /tickets/list/open
        """
        logger.info("Fetching open tickets from ClickBank")
        # NOTE: Using a hypothetical endpoint as per requirements
        endpoint = "/tickets/list/open"
        
        # In a real implementation, this would return the 'ticket' list from response
        # data = await self._get(endpoint)
        # return data.get("ticket", [])
        
        # Mocking for now as per instructions
        logger.warning(f"Returning mock data for {endpoint}")
        return [
            {"ticketId": "123", "status": "OPEN", "type": "TECH_SUPPORT"},
            {"ticketId": "456", "status": "OPEN", "type": "REFUND_REQUEST"}
        ]

    async def execute_refund(self, receipt_id: str, amount: Optional[float] = None) -> Dict[str, Any]:
        """
        Executes a refund for a given receipt ID.
        """
        logger.info(f"Executing refund for receipt {receipt_id} (Amount: {amount or 'Full'})")
        endpoint = f"/orders/{receipt_id}/refund"
        data = {}
        if amount:
            data["refundAmount"] = amount
            
        # Mocking API call
        logger.warning(f"Mocking refund POST to {endpoint}")
        return {"receipt": receipt_id, "status": "REFUNDED", "amount": amount}

    async def mark_return_received(self, receipt_id: str) -> Dict[str, Any]:
        """
        Marks a physical return as received for a given receipt ID.
        """
        logger.info(f"Marking return as received for receipt {receipt_id}")
        endpoint = f"/orders/{receipt_id}/return"
        
        # Mocking API call
        logger.warning(f"Mocking return-received POST to {endpoint}")
        return {"receipt": receipt_id, "status": "RETURN_RECEIVED"}
