# # from typing import Dict, Any
# # from loguru import logger
# # from app.integrations.chatwoot.client import ChatwootClient

# # class ChatwootActionService:
# #     """
# #     Service responsible for executing actions in Chatwoot based on processor output.
# #     """
# #     def __init__(self, chatwoot_client: ChatwootClient):
# #         self.chatwoot_client = chatwoot_client

# #     async def execute_action(self, processor_output: Dict[str, Any]) -> None:
# #         """
# #         Executes the recommended action from the TicketProcessor in Chatwoot.
# #         """
# #         ticket_id = processor_output.get("ticketId", "UNKNOWN")
# #         action = processor_output.get("action", "WAIT")
# #         # In a real system, ticket_id might map to a chatwoot conversation_id
# #         # For this prototype, we'll assume the processor output contains the conversation_id
# #         conversation_id = processor_output.get("conversation_id", ticket_id)

# #         logger.info(f"Executing Chatwoot action: {action} for ticket {ticket_id}")

# #         if action in ["RESPOND", "REFUND_PENDING_APPROVAL"]:
# #             response_text = processor_output.get("proposed_response", "")
# #             if response_text:
# #                 await self.chatwoot_client.send_message(conversation_id, response_text)
# #                 logger.success(f"Response sent to Chatwoot for ticket {ticket_id}")
# #             else:
# #                 logger.warning(f"Action {action} requested but no proposed response found for {ticket_id}")

# #         elif action == "ESCALATE":
# #             reasons = ", ".join(processor_output.get("reasons", []))
# #             note_content = f"ACTION REQUIRED: Ticket escalated for human review. Reasons: {reasons}"
# #             await self.chatwoot_client.add_internal_note(conversation_id, note_content)
# #             logger.warning(f"Escalation note added to Chatwoot for ticket {ticket_id}")

# #         elif action == "WAIT":
# #             logger.info(f"Action is WAIT for ticket {ticket_id}. No action taken in Chatwoot.")

# #         else:
# #             logger.error(f"Unknown action {action} for ticket {ticket_id}")

# # # Example Usage (Mocked)
# # # async def example():
# # #     client = ChatwootClient()
# # #     service = ChatwootActionService(chatwoot_client=client)
# # #     mock_output = {
# # #         "ticketId": "TK-101",
# # #         "conversation_id": "123",
# # #         "action": "RESPOND",
# # #         "proposed_response": "Hello, how can I help you today?"
# # #     }
# # #     await service.execute_action(mock_output)




# from typing import Dict, Any
# from loguru import logger
# from app.integrations.chatwoot.client import ChatwootClient


# class ChatwootActionService:
#     """
#     Service responsible for executing actions in Chatwoot based on processor output.

#     NOTE:
#     In the current phase, Chatwoot message sending is intentionally DISABLED.
#     This avoids 404 errors caused by missing conversation mappings and allows
#     safe backend validation (AI + rules + refund logic).
#     """

#     def __init__(self, chatwoot_client: ChatwootClient):
#         self.chatwoot_client = chatwoot_client

#     async def execute_action(self, processor_output: Dict[str, Any]) -> None:
#         """
#         TEMPORARILY DISABLED IMPLEMENTATION

#         - No messages will be sent to Chatwoot
#         - No internal notes will be created
#         - Worker will continue running safely
#         """

#         ticket_id = processor_output.get("ticketId", "UNKNOWN")
#         action = processor_output.get("action", "WAIT")

#         logger.info(
#             f"[CHATWOOT DISABLED] Action='{action}' for ticket='{ticket_id}'. "
#             "Chatwoot execution skipped in current phase."
#         )

#         # ---- DISABLED CODE (INTENTIONAL) ----
#         # The following logic is preserved for future enablement
#         # once conversation creation and ID mapping are implemented.

#         """
#         conversation_id = processor_output.get("conversation_id", ticket_id)

#         if action in ["RESPOND", "REFUND_PENDING_APPROVAL"]:
#             response_text = processor_output.get("proposed_response", "")
#             if response_text:
#                 await self.chatwoot_client.send_message(conversation_id, response_text)
#                 logger.success(f"Response sent to Chatwoot for ticket {ticket_id}")
#             else:
#                 logger.warning(
#                     f"Action {action} requested but no proposed response found for {ticket_id}"
#                 )

#         elif action == "ESCALATE":
#             reasons = ", ".join(processor_output.get("reasons", []))
#             note_content = (
#                 f"ACTION REQUIRED: Ticket escalated for human review. "
#                 f"Reasons: {reasons}"
#             )
#             await self.chatwoot_client.add_internal_note(conversation_id, note_content)
#             logger.warning(f"Escalation note added to Chatwoot for ticket {ticket_id}")

#         elif action == "WAIT":
#             logger.info(
#                 f"Action is WAIT for ticket {ticket_id}. No action taken in Chatwoot."
#             )

#         else:
#             logger.error(f"Unknown action {action} for ticket {ticket_id}")
#         """

#         return



from typing import Dict, Any, Optional
from loguru import logger

# NOTE:
# ChatwootClient is intentionally NOT imported in this phase
# to avoid unnecessary dependency initialization.
# It will be reintroduced in Phase 2 (UI automation).
# from app.integrations.chatwoot.client import ChatwootClient


class ChatwootActionService:
    """
    Chatwoot Action Service (PHASED IMPLEMENTATION)

    CURRENT PHASE:
    - Chatwoot execution is intentionally DISABLED
    - This service acts as a NO-OP (no operation)

    REASON:
    - Conversation auto-creation is not implemented yet
    - Prevents 404 errors and unintended customer messages
    - Allows safe validation of AI, rules, INS, and refund logic

    FUTURE PHASE:
    - ChatwootClient will be re-enabled
    - Conversation mapping will be added
    """

    def __init__(self, chatwoot_client: Optional[Any] = None):
        # Dependency intentionally optional
        self.chatwoot_client = chatwoot_client

    async def execute_action(self, processor_output: Dict[str, Any]) -> None:
        """
        NO-OP IMPLEMENTATION (INTENTIONAL)

        - Does NOT send messages
        - Does NOT create internal notes
        - Does NOT escalate tickets
        - Logs the intended action for observability only
        """

        ticket_id = processor_output.get("ticketId", "UNKNOWN")
        action = processor_output.get("action", "WAIT")

        logger.info(
            f"[CHATWOOT DISABLED] Intended action='{action}' "
            f"for ticket='{ticket_id}'. Execution skipped."
        )

        # ------------------------------------------------------------------
        # PRESERVED LOGIC (DISABLED — DO NOT REMOVE)
        # ------------------------------------------------------------------
        # This block will be enabled once Chatwoot conversation creation
        # and ticket-to-conversation mapping are implemented.
        """
        conversation_id = processor_output.get("conversation_id", ticket_id)

        if action in ["RESPOND", "REFUND_PENDING_APPROVAL"]:
            response_text = processor_output.get("proposed_response", "")
            if response_text:
                await self.chatwoot_client.send_message(
                    conversation_id, response_text
                )
                logger.success(
                    f"Response sent to Chatwoot for ticket {ticket_id}"
                )

        elif action == "ESCALATE":
            reasons = ", ".join(processor_output.get("reasons", []))
            note_content = (
                f"ACTION REQUIRED: Ticket escalated for human review. "
                f"Reasons: {reasons}"
            )
            await self.chatwoot_client.add_internal_note(
                conversation_id, note_content
            )
            logger.warning(
                f"Escalation note added to Chatwoot for ticket {ticket_id}"
            )
        """

        # Explicit NO-OP return
        return None

