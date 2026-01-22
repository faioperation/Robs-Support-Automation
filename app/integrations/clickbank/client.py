# # # from typing import Any, Dict, List, Optional
# # # import httpx
# # # from loguru import logger
# # # from app.core.config import settings

# # # class ClickBankClient:
# # #     """
# # #     Client for interacting with ClickBank API.
# # #     """
# # #     def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
# # #         self.api_key = api_key or settings.CLICKBANK_API_KEY
# # #         self.base_url = (base_url or settings.CLICKBANK_BASE_URL).rstrip("/")
# # #         self.headers = {
# # #             "Accept": "application/json",
# # #             "Authorization": self.api_key,
# # #         }

# # #     async def _get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
# # #         url = f"{self.base_url}/{endpoint.lstrip('/')}"
# # #         logger.debug(f"Making GET request to ClickBank: {url}")
        
# # #         async with httpx.AsyncClient() as client:
# # #             try:
# # #                 response = await client.get(
# # #                     url, 
# # #                     headers=self.headers, 
# # #                     params=params,
# # #                     timeout=30.0
# # #                 )
# # #                 response.raise_for_status()
# # #                 return response.json()
# # #             except httpx.HTTPStatusError as e:
# # #                 logger.error(f"ClickBank API error: {e.response.status_code} - {e.response.text}")
# # #                 raise
# # #             except Exception as e:
# # #                 logger.error(f"Unexpected error calling ClickBank API: {str(e)}")
# # #                 raise

# # #     async def list_open_tickets(self) -> List[Dict[str, Any]]:
# # #         """
# # #         Lists all open tickets from ClickBank.
# # #         Mock endpoint: /tickets/list/open
# # #         """
# # #         logger.info("Fetching open tickets from ClickBank")
# # #         # NOTE: Using a hypothetical endpoint as per requirements
# # #         endpoint = "/tickets/list/open"
        
# # #         # In a real implementation, this would return the 'ticket' list from response
# # #         # data = await self._get(endpoint)
# # #         # return data.get("ticket", [])
        
# # #         # Mocking for now as per instructions
# # #         logger.warning(f"Returning mock data for {endpoint}")
# # #         return [
# # #             {"ticketId": "123", "status": "OPEN", "type": "TECH_SUPPORT"},
# # #             {"ticketId": "456", "status": "OPEN", "type": "REFUND_REQUEST"}
# # #         ]

# # #     async def execute_refund(self, receipt_id: str, amount: Optional[float] = None) -> Dict[str, Any]:
# # #         """
# # #         Executes a refund for a given receipt ID.
# # #         """
# # #         logger.info(f"Executing refund for receipt {receipt_id} (Amount: {amount or 'Full'})")
# # #         endpoint = f"/orders/{receipt_id}/refund"
# # #         data = {}
# # #         if amount:
# # #             data["refundAmount"] = amount
            
# # #         # Mocking API call
# # #         logger.warning(f"Mocking refund POST to {endpoint}")
# # #         return {"receipt": receipt_id, "status": "REFUNDED", "amount": amount}

# # #     async def mark_return_received(self, receipt_id: str) -> Dict[str, Any]:
# # #         """
# # #         Marks a physical return as received for a given receipt ID.
# # #         """
# # #         logger.info(f"Marking return as received for receipt {receipt_id}")
# # #         endpoint = f"/orders/{receipt_id}/return"
        
# # #         # Mocking API call
# # #         logger.warning(f"Mocking return-received POST to {endpoint}")
# # #         return {"receipt": receipt_id, "status": "RETURN_RECEIVED"}





# # from typing import Any, Dict, List, Optional
# # import httpx
# # from loguru import logger
# # from app.core.config import settings


# # class ClickBankClient:
# #     """
# #     Client for interacting with ClickBank API.
# #     """

# #     def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
# #         self.api_key = api_key or settings.CLICKBANK_API_KEY
# #         self.base_url = (base_url or settings.CLICKBANK_BASE_URL).rstrip("/")
# #         self.headers = {
# #             "Accept": "application/json",
# #             "Authorization": self.api_key,
# #         }

# #     async def _get(
# #         self, endpoint: str, params: Optional[Dict[str, Any]] = None
# #     ) -> Dict[str, Any]:
# #         url = f"{self.base_url}/{endpoint.lstrip('/')}"
# #         logger.debug(f"Making GET request to ClickBank: {url}")

# #         async with httpx.AsyncClient() as client:
# #             try:
# #                 response = await client.get(
# #                     url,
# #                     headers=self.headers,
# #                     params=params,
# #                     timeout=30.0,
# #                 )
# #                 response.raise_for_status()
# #                 return response.json()
# #             except httpx.HTTPStatusError as e:
# #                 logger.error(
# #                     f"ClickBank API error: {e.response.status_code} - {e.response.text}"
# #                 )
# #                 raise
# #             except Exception as e:
# #                 logger.error(
# #                     f"Unexpected error calling ClickBank API: {str(e)}"
# #                 )
# #                 raise

# #     async def list_open_tickets(self) -> List[Dict[str, Any]]:
# #         """
# #         Lists all open tickets from ClickBank.

# #         IMPORTANT:
# #         - Real ClickBank ticket listing endpoint is NOT confirmed yet.
# #         - Mock response is intentionally DISABLED.
# #         - Returning empty list to keep worker stable and production-safe.
# #         """
# #         logger.info("Fetching open tickets from ClickBank")

# #         # Hypothetical endpoint (DO NOT USE until confirmed)
# #         # endpoint = "/tickets/list/open"

# #         # Real implementation (DISABLED for now)
# #         # data = await self._get(endpoint)
# #         # return data.get("ticket", [])

# #         # Mock implementation (DISABLED intentionally)
# #         # logger.warning(f"Returning mock data for {endpoint}")
# #         # return [
# #         #     {"ticketId": "123", "status": "OPEN", "type": "TECH_SUPPORT"},
# #         #     {"ticketId": "456", "status": "OPEN", "type": "REFUND_REQUEST"},
# #         # ]

# #         logger.warning(
# #             "ClickBank ticket listing endpoint not configured. Returning empty list."
# #         )
# #         return []

# #     async def execute_refund(
# #         self, receipt_id: str, amount: Optional[float] = None
# #     ) -> Dict[str, Any]:
# #         """
# #         Executes a refund for a given receipt ID.

# #         NOTE:
# #         This method is intentionally mocked.
# #         Real refund execution will be enabled only after full validation.
# #         """
# #         logger.info(
# #             f"Executing refund for receipt {receipt_id} (Amount: {amount or 'Full'})"
# #         )

# #         # Real endpoint example (DO NOT ENABLE YET)
# #         # endpoint = f"/orders/{receipt_id}/refund"
# #         # payload = {}
# #         # if amount:
# #         #     payload["refundAmount"] = amount
# #         # return await self._post(endpoint, payload)

# #         logger.warning("Mocking refund execution (no real refund sent)")
# #         return {
# #             "receipt": receipt_id,
# #             "status": "REFUND_MOCKED",
# #             "amount": amount,
# #         }

# #     async def mark_return_received(self, receipt_id: str) -> Dict[str, Any]:
# #         """
# #         Marks a physical return as received.

# #         NOTE:
# #         This is a mocked placeholder.
# #         """
# #         logger.info(
# #             f"Marking return as received for receipt {receipt_id}"
# #         )

# #         # Real endpoint example (DISABLED)
# #         # endpoint = f"/orders/{receipt_id}/return"
# #         # return await self._post(endpoint)

# #         logger.warning("Mocking return-received confirmation")
# #         return {
# #             "receipt": receipt_id,
# #             "status": "RETURN_RECEIVED_MOCKED",
# #         }



# from typing import Any, Dict, List, Optional
# import httpx
# from loguru import logger
# from app.core.config import settings


# class ClickBankClient:
#     """
#     Client for interacting with ClickBank APIs.

#     IMPORTANT DESIGN NOTES:
#     - ClickBank does NOT reliably support polling support/refund tickets.
#     - Primary event source is INS (Instant Notification Service).
#     - Tickets API is used ONLY for fetching/updating a ticket by ID.
#     """

#     def __init__(
#         self,
#         api_key: Optional[str] = None,
#         base_url: Optional[str] = None,
#     ):
#         self.api_key = api_key or settings.CLICKBANK_API_KEY
#         self.base_url = (base_url or settings.CLICKBANK_BASE_URL).rstrip("/")
#         self.headers = {
#             "Accept": "application/json",
#             "Authorization": self.api_key,
#         }

#     # ------------------------------------------------------------------
#     # Internal HTTP helpers
#     # ------------------------------------------------------------------

#     async def _get(
#         self,
#         endpoint: str,
#         params: Optional[Dict[str, Any]] = None,
#     ) -> Dict[str, Any]:
#         url = f"{self.base_url}/{endpoint.lstrip('/')}"
#         logger.debug(f"ClickBank GET → {url}")

#         async with httpx.AsyncClient() as client:
#             response = await client.get(
#                 url,
#                 headers=self.headers,
#                 params=params,
#                 timeout=30.0,
#             )
#             response.raise_for_status()
#             return response.json()

#     async def _post(
#         self,
#         endpoint: str,
#         payload: Optional[Dict[str, Any]] = None,
#     ) -> Dict[str, Any]:
#         url = f"{self.base_url}/{endpoint.lstrip('/')}"
#         logger.debug(f"ClickBank POST → {url}")

#         async with httpx.AsyncClient() as client:
#             response = await client.post(
#                 url,
#                 headers=self.headers,
#                 json=payload or {},
#                 timeout=30.0,
#             )
#             response.raise_for_status()
#             return response.json()

#     # ------------------------------------------------------------------
#     # Ticket APIs
#     # ------------------------------------------------------------------

#     async def list_open_tickets(self) -> List[Dict[str, Any]]:
#         """
#         NOT SUPPORTED.

#         ClickBank does not provide a reliable API for polling support tickets.
#         All ticket-related flows MUST originate from INS events.

#         This method is intentionally disabled to prevent misuse.
#         """
#         logger.warning(
#             "list_open_tickets() called, but ClickBank does not support ticket polling. "
#             "Use INS webhook instead."
#         )
#         return []

#     async def get_ticket_by_id(self, ticket_id: str) -> Dict[str, Any]:
#         """
#         Fetch a single support ticket by ID.

#         NOTE:
#         - This uses the official Tickets API.
#         - Enabled only when a ticket ID is received via INS.
#         """
#         logger.info(f"Fetching ClickBank ticket details for ticket_id={ticket_id}")

#         # REAL endpoint (enable when ready)
#         # endpoint = f"/tickets/{ticket_id}"
#         # return await self._get(endpoint)

#         logger.warning("Ticket fetch is currently mocked (endpoint not enabled)")
#         return {
#             "ticketId": ticket_id,
#             "status": "MOCKED",
#             "message": "Ticket fetch not enabled yet",
#         }

#     # ------------------------------------------------------------------
#     # Refund APIs (Guarded / Mocked)
#     # ------------------------------------------------------------------

#     async def execute_refund(
#         self,
#         receipt_id: str,
#         amount: Optional[float] = None,
#     ) -> Dict[str, Any]:
#         """
#         Execute a refund for a given receipt.

#         SAFETY:
#         - Called only after RuleEngine + DecisionRouter approval.
#         - Currently mocked to avoid accidental refunds.
#         """
#         logger.info(
#             f"Refund requested for receipt={receipt_id}, amount={amount or 'FULL'}"
#         )

#         # REAL endpoint (enable only in STEP 3B)
#         # endpoint = f"/orders/{receipt_id}/refund"
#         # payload = {}
#         # if amount:
#         #     payload["refundAmount"] = amount
#         # return await self._post(endpoint, payload)

#         logger.warning("Refund execution is MOCKED (no real refund sent)")
#         return {
#             "receipt": receipt_id,
#             "status": "REFUND_MOCKED",
#             "amount": amount,
#         }

#     async def mark_return_received(self, receipt_id: str) -> Dict[str, Any]:
#         """
#         Mark a physical return as received.

#         NOTE:
#         Mocked placeholder for future physical product workflows.
#         """
#         logger.info(f"Marking return received for receipt={receipt_id}")

#         # REAL endpoint example (disabled)
#         # endpoint = f"/orders/{receipt_id}/return"
#         # return await self._post(endpoint)

#         logger.warning("Return confirmation is MOCKED")
#         return {
#             "receipt": receipt_id,
#             "status": "RETURN_RECEIVED_MOCKED",
#         }



from typing import Any, Dict, List, Optional
import httpx
from loguru import logger
from app.core.config import settings


class ClickBankClient:
    """
    Client for interacting with ClickBank APIs.

    DESIGN NOTES:
    - ClickBank does NOT support polling support/refund tickets.
    - Primary event source is INS (Instant Notification Service).
    - Tickets API is used ONLY for fetching/updating a ticket by ID.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
    ):
        self.api_key = api_key or settings.CLICKBANK_API_KEY
        self.base_url = (base_url or settings.CLICKBANK_BASE_URL).rstrip("/")

        self.headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "Authorization": self.api_key,
        }

        # Shared async HTTP client (connection pooling)
        self._client = httpx.AsyncClient(timeout=30.0)

    async def close(self) -> None:
        """Gracefully close HTTP connections."""
        await self._client.aclose()

    # ------------------------------------------------------------------
    # Internal HTTP helpers
    # ------------------------------------------------------------------

    async def _get(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        logger.debug(f"ClickBank GET → {url}")

        try:
            response = await self._client.get(
                url,
                headers=self.headers,
                params=params,
            )
            response.raise_for_status()
            return response.json()

        except httpx.HTTPStatusError as e:
            logger.error(
                f"ClickBank GET failed [{e.response.status_code}] → {e.response.text}"
            )
            raise
        except Exception as e:
            logger.error(f"Unexpected ClickBank GET error → {str(e)}")
            raise

    async def _post(
        self,
        endpoint: str,
        payload: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        logger.debug(f"ClickBank POST → {url}")

        try:
            response = await self._client.post(
                url,
                headers=self.headers,
                json=payload or {},
            )
            response.raise_for_status()
            return response.json()

        except httpx.HTTPStatusError as e:
            logger.error(
                f"ClickBank POST failed [{e.response.status_code}] → {e.response.text}"
            )
            raise
        except Exception as e:
            logger.error(f"Unexpected ClickBank POST error → {str(e)}")
            raise

    # ------------------------------------------------------------------
    # Ticket APIs
    # ------------------------------------------------------------------

    async def list_open_tickets(self) -> List[Dict[str, Any]]:
        """
        NOT SUPPORTED.

        ClickBank does not provide a reliable API for polling support tickets.
        All ticket workflows MUST originate from INS events.
        """
        logger.warning(
            "list_open_tickets() called, but ClickBank does not support ticket polling. "
            "Use INS webhook instead."
        )
        return []

    async def get_ticket_by_id(self, ticket_id: str) -> Dict[str, Any]:
        """
        Fetch a single support ticket by ID.

        Enabled ONLY when ticket_id is received via INS.
        """
        logger.info(f"Fetching ClickBank ticket details → ticket_id={ticket_id}")

        # REAL endpoint (enable when confirmed)
        # endpoint = f"/tickets/{ticket_id}"
        # return await self._get(endpoint)

        logger.warning("Ticket fetch is MOCKED (endpoint not enabled yet)")
        return {
            "ticketId": ticket_id,
            "status": "MOCKED",
            "message": "Ticket fetch not enabled yet",
        }

    # ------------------------------------------------------------------
    # Refund APIs (Guarded / Mocked)
    # ------------------------------------------------------------------

    async def execute_refund(
        self,
        receipt_id: str,
        amount: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        Execute a refund for a given receipt.

        SAFETY:
        - Allowed only after RuleEngine + DecisionRouter approval.
        - Currently mocked to prevent accidental refunds.
        """
        logger.info(
            f"Refund requested → receipt={receipt_id}, amount={amount or 'FULL'}"
        )

        # REAL endpoint (enable only in STEP 3B)
        # endpoint = f"/orders/{receipt_id}/refund"
        # payload = {}
        # if amount:
        #     payload["refundAmount"] = amount
        # return await self._post(endpoint, payload)

        logger.warning("Refund execution is MOCKED (no real refund sent)")
        return {
            "receipt": receipt_id,
            "status": "REFUND_MOCKED",
            "amount": amount,
        }

    async def mark_return_received(self, receipt_id: str) -> Dict[str, Any]:
        """
        Mark a physical return as received.

        Mocked placeholder for future physical-product workflows.
        """
        logger.info(f"Return received → receipt={receipt_id}")

        # REAL endpoint (disabled)
        # endpoint = f"/orders/{receipt_id}/return"
        # return await self._post(endpoint)

        logger.warning("Return confirmation is MOCKED")
        return {
            "receipt": receipt_id,
            "status": "RETURN_RECEIVED_MOCKED",
        }
