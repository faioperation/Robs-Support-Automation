from loguru import logger
from typing import Dict, Any, Optional
from app.integrations.chatwoot.client import ChatwootClient
from app.services.chatwoot_storage import ChatwootStorage

class ChatwootBootstrapService:
    """
    Service to ensure every INS event is linked to a Chatwoot conversation.
    """
    def __init__(self, chatwoot_client: ChatwootClient, storage: ChatwootStorage):
        self.client = chatwoot_client
        self.storage = storage

    async def bootstrap_conversation(self, receipt_id: str, payload: Dict[str, Any]) -> Optional[int]:
        """
        Finds or creates a Chatwoot conversation for the given receipt_id.
        """
        # 1. Check persistence
        conv_id = self.storage.get_conversation_id(receipt_id)
        if conv_id:
            logger.debug(f"Reusing existing Chatwoot conversation {conv_id} for receipt {receipt_id}")
            return conv_id

        # 2. Not found, create bootstrap
        logger.info(f"Bootstrapping new Chatwoot conversation for receipt: {receipt_id}")
        
        try:
            # 2a. Find or create contact
            email = payload.get("customerEmail") or payload.get("email")
            contact = await self.client.create_or_find_contact(email=email, external_id=receipt_id)
            contact_id = contact.get("id") or contact.get("payload", {}).get("id")
            
            if not contact_id:
                logger.error(f"Failed to resolve Chatwoot contact for {receipt_id}")
                return None

            # 2b. Create conversation
            conv_resp = await self.client.create_conversation(contact_id=contact_id)
            new_conv_id = conv_resp.get("id") or conv_resp.get("payload", {}).get("id")
            
            if not new_conv_id:
                logger.error(f"Failed to create Chatwoot conversation for contact {contact_id}")
                return None

            # 2c. Save mapping
            self.storage.save_mapping(receipt_id, new_conv_id)
            logger.success(f"Successfully linked receipt {receipt_id} to Chatwoot conversation {new_conv_id}")
            
            return new_conv_id

        except Exception as e:
            logger.error(f"Error bootstrapping Chatwoot conversation for {receipt_id}: {str(e)}")
            return None
