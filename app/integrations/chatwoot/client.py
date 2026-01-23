import httpx
from datetime import datetime
from typing import Dict, List, Any, Optional
from loguru import logger
from app.core.config import settings

class ChatwootClient:
    """
    Client for interacting with Chatwoot API.
    """
    def __init__(
        self, 
        api_key: Optional[str] = None, 
        base_url: Optional[str] = None,
        account_id: Optional[str] = None
    ):
        self.api_key = api_key or settings.CHATWOOT_API_KEY
        self.base_url = (base_url or settings.CHATWOOT_BASE_URL).rstrip("/")
        self.account_id = account_id or settings.CHATWOOT_ACCOUNT_ID
        self.inbox_id = settings.CHATWOOT_INBOX_ID
        self.headers = {
            "api_access_token": self.api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    async def _get(self, endpoint: str) -> Dict[str, Any]:
        url = f"{self.base_url}/api/v1/accounts/{self.account_id}/{endpoint.lstrip('/')}"
        logger.debug(f"Making GET request to Chatwoot: {url}")
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url, headers=self.headers, timeout=30.0)
                response.raise_for_status()
                return response.json()
            except Exception as e:
                logger.error(f"Chatwoot GET error: {str(e)}")
                raise

    async def create_or_find_contact(self, email: Optional[str], external_id: str) -> Dict[str, Any]:
        """
        Finds a contact by external_id (receipt_id) or creates it.
        """
        endpoint = "contacts/search"
        full_url = f"{self.base_url}/api/v1/accounts/{self.account_id}/{endpoint}?q={external_id}"
        
        async with httpx.AsyncClient() as client:
            resp = await client.get(full_url, headers=self.headers)
            if resp.status_code == 200:
                contacts = resp.json().get("payload", [])
                if contacts:
                    logger.debug(f"Found existing contact for external_id: {external_id}")
                    return contacts[0]

        # Create if not found
        logger.info(f"Creating new contact for external_id: {external_id}")
        data = {
            "name": f"ClickBank Customer {external_id}",
            "identifier": external_id
        }
        if email:
            data["email"] = email
            
        return await self._post("contacts", data)

    async def create_conversation(self, contact_id: int) -> Dict[str, Any]:
        """
        Creates a new conversation for a contact in the specified inbox.
        """
        logger.info(f"Creating new conversation for contact_id: {contact_id}")
        data = {
            "source_id": f"cb-{contact_id}-{datetime.now().timestamp()}", # Unique source ID
            "contact_id": contact_id,
            "inbox_id": self.inbox_id
        }
        return await self._post("conversations", data)

    async def _post(self, endpoint: str, data: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{self.base_url}/api/v1/accounts/{self.account_id}/{endpoint.lstrip('/')}"
        logger.debug(f"Making POST request to Chatwoot: {url}")
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    url, 
                    headers=self.headers, 
                    json=data,
                    timeout=30.0
                )
                response.raise_for_status()
                return response.json()
            except httpx.HTTPStatusError as e:
                logger.error(f"Chatwoot API error: {e.response.status_code} - {e.response.text}")
                raise
            except Exception as e:
                logger.error(f"Unexpected error calling Chatwoot API: {str(e)}")
                raise

    async def send_message(self, conversation_id: str, content: str) -> Dict[str, Any]:
        """
        Sends a public message to a conversation.
        """
        logger.info(f"Sending message to Chatwoot conversation {conversation_id}")
        endpoint = f"conversations/{conversation_id}/messages"
        data = {
            "content": content,
            "message_type": "outgoing"
        }
        return await self._post(endpoint, data)

    async def add_internal_note(self, conversation_id: str, content: str) -> Dict[str, Any]:
        """
        Adds an internal note (private message) to a conversation.
        """
        logger.info(f"Adding internal note to Chatwoot conversation {conversation_id}")
        endpoint = f"conversations/{conversation_id}/messages"
        data = {
            "content": content,
            "message_type": "outgoing",
            "private": True
        }
        return await self._post(endpoint, data)

    async def add_labels(self, conversation_id: str, labels: List[str]) -> Dict[str, Any]:
        """
        Adds labels to a conversation.
        """
        logger.info(f"Adding labels {labels} to Chatwoot conversation {conversation_id}")
        endpoint = f"conversations/{conversation_id}/labels"
        data = {
            "labels": labels
        }
        return await self._post(endpoint, data)
