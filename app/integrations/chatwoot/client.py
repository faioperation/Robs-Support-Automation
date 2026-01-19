import httpx
from typing import Dict, Any, Optional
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
        self.headers = {
            "api_access_token": self.api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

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
