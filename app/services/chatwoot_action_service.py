from typing import Dict, Any
from loguru import logger
from app.integrations.chatwoot.client import ChatwootClient

class ChatwootActionService:
    """
    Service responsible for executing actions in Chatwoot based on processor output.
    """
    def __init__(self, chatwoot_client: ChatwootClient):
        self.chatwoot_client = chatwoot_client

    async def execute_action(self, processor_output: Dict[str, Any]) -> None:
        """
        Executes the recommended action from the TicketProcessor in Chatwoot.
        """
        ticket_id = processor_output.get("ticketId", "UNKNOWN")
        action = processor_output.get("action", "WAIT")
        # In a real system, ticket_id might map to a chatwoot conversation_id
        # For this prototype, we'll assume the processor output contains the conversation_id
        conversation_id = processor_output.get("conversation_id", ticket_id)

        logger.info(f"Executing Chatwoot action: {action} for ticket {ticket_id}")

        if action in ["RESPOND", "REFUND_PENDING_APPROVAL"]:
            response_text = processor_output.get("proposed_response", "")
            if response_text:
                await self.chatwoot_client.send_message(conversation_id, response_text)
                logger.success(f"Response sent to Chatwoot for ticket {ticket_id}")
            else:
                logger.warning(f"Action {action} requested but no proposed response found for {ticket_id}")

        elif action == "ESCALATE":
            reasons = ", ".join(processor_output.get("reasons", []))
            note_content = f"ACTION REQUIRED: Ticket escalated for human review. Reasons: {reasons}"
            await self.chatwoot_client.add_internal_note(conversation_id, note_content)
            logger.warning(f"Escalation note added to Chatwoot for ticket {ticket_id}")

        elif action == "WAIT":
            logger.info(f"Action is WAIT for ticket {ticket_id}. No action taken in Chatwoot.")

        else:
            logger.error(f"Unknown action {action} for ticket {ticket_id}")

# Example Usage (Mocked)
# async def example():
#     client = ChatwootClient()
#     service = ChatwootActionService(chatwoot_client=client)
#     mock_output = {
#         "ticketId": "TK-101",
#         "conversation_id": "123",
#         "action": "RESPOND",
#         "proposed_response": "Hello, how can I help you today?"
#     }
#     await service.execute_action(mock_output)
