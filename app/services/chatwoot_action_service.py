from typing import Dict, Any, Optional, List
from loguru import logger
from app.integrations.chatwoot.client import ChatwootClient
from app.core.config import settings

class ChatwootActionService:
    """
    Service responsible for executing actions in Chatwoot based on processor and router output.
    Phase 2B: Controlled public replies for safe SUPPORT/INFO intents.
    """

    def __init__(self, chatwoot_client: ChatwootClient):
        self.chatwoot_client = chatwoot_client
        self.safe_intents = ["SUPPORT", "SAVE_THE_SALE", "INFO_REQUEST"]

    async def send_public_reply_if_safe(
        self, 
        processor_output: Dict[str, Any], 
        router_decision: str,
        conversation_id: int
    ) -> Dict[str, Any]:
        """
        [PHASE 2B] Sends a public message to Chatwoot ONLY if criteria are met.
        Strictly prevents auto-replies for refund or escalation cases.
        """
        ticket_id = processor_output.get("ticketId", "UNKNOWN")
        intent = processor_output.get("intent", "UNKNOWN")
        action = processor_output.get("action", "WAIT")
        response_text = processor_output.get("proposed_response")

        if not settings.CHATWOOT_ENABLED:
            logger.info(f"[PHASE 2B] Chatwoot disabled by flag (ticket={ticket_id})")
            return {"status": "SKIPPED", "reason": "Chatwoot disabled"}

        # 1. Decision Guard: Only LOG_ONLY events get public replies
        if router_decision != "LOG_ONLY":
            logger.warning(f"[PHASE 2B] Public reply skipped (reason={router_decision}) for ticket={ticket_id}")
            return {"status": "SKIPPED", "reason": f"Router decision was {router_decision}"}

        # 2. Escalation Guard: Never reply if escalation is flagged
        if action == "ESCALATE":
            logger.warning(f"[PHASE 2B] Public reply skipped (reason=ESCALATION) for ticket={ticket_id}")
            return {"status": "SKIPPED", "reason": "Escalation flagged"}

        # 3. Intent Guard: Only safe intents allowed
        if intent not in self.safe_intents:
            logger.info(f"[PHASE 2B] Public reply skipped (intent={intent} is not in safe list) for ticket={ticket_id}")
            return {"status": "SKIPPED", "reason": f"Intent {intent} not safe for auto-reply"}

        # 4. Content Check
        if not response_text:
            logger.warning(f"[PHASE 2B] Public reply skipped (no proposed response) for ticket={ticket_id}")
            return {"status": "SKIPPED", "reason": "Missing response text"}

        # 5. Execution (Public Message)
        try:
            logger.info(f"[PHASE 2B] Public reply allowed for ticket={ticket_id}, intent={intent}")
            
            await self.chatwoot_client.send_message(str(conversation_id), response_text)
            
            logger.success(f"[CHATWOOT PUBLIC MESSAGE SENT] ticket={ticket_id}, conv={conversation_id}")
            return {"status": "SUCCESS", "conversation_id": conversation_id}

        except Exception as e:
            logger.error(f"[PHASE 2B] Failed to send public reply for {ticket_id}: {str(e)}")
            return {"status": "FAILED", "error": str(e)}

    async def post_trust_ux_notes(
        self, 
        processor_output: Dict[str, Any], 
        router_decision: str, 
        conversation_id: int,
        public_reply_sent: bool = False
    ) -> None:
        """
        [PHASE 2C] Posts scenario-specific internal notes and tags for internal clarity.
        NO customer-facing impact.
        """
        if not settings.CHATWOOT_ENABLED:
            return

        receipt_id = processor_output.get("receipt_id") or processor_output.get("ticketId", "UNKNOWN")
        metadata = processor_output.get("metadata", {})
        source = metadata.get("source", "UNKNOWN")
        
        try:
            # 1. Escalation Case
            if router_decision == "QUEUE_ESCALATION" or processor_output.get("action") == "ESCALATE":
                reasons = processor_output.get("reasons", ["Manual review flag"])
                note = (
                    f"⚠️ [TRUST UX] Human review required — AI intentionally did not reply.\n"
                    f"Receipt: {receipt_id}\n"
                    f"Source: {source}\n"
                    f"Reason: {', '.join(reasons)}"
                )
                await self.chatwoot_client.add_internal_note(str(conversation_id), note)
                await self.chatwoot_client.add_labels(str(conversation_id), ["ai-silent"])
                logger.info(f"Posted Trust UX escalation note for {receipt_id}")

            # 2. Refund Case
            elif router_decision == "QUEUE_REFUND":
                reason = processor_output.get("refund_reason", "Policy match")
                note = (
                    f"💰 [TRUST UX] Refund processing initiated.\n"
                    f"Receipt: {receipt_id}\n"
                    f"Reason: {reason}\n"
                    f"Status: Guarded/Mocked"
                )
                await self.chatwoot_client.add_internal_note(str(conversation_id), note)
                await self.chatwoot_client.add_labels(str(conversation_id), ["ai-reviewed", "refund-queued"])
                logger.info(f"Posted Trust UX refund note for {receipt_id}")

            # 3. Safe Reply Case
            elif public_reply_sent:
                note = "✅ [TRUST UX] AI sent a safe public reply."
                await self.chatwoot_client.add_internal_note(str(conversation_id), note)
                await self.chatwoot_client.add_labels(str(conversation_id), ["ai-replied"])
                logger.info(f"Posted Trust UX safe reply note for {receipt_id}")

        except Exception as e:
            logger.error(f"Failed to post Trust UX notes for {receipt_id}: {str(e)}")

    async def execute_action(self, processor_output: Dict[str, Any]) -> None:
        """
        Legacy entry point (maintained for compatibility with older polling flows).
        In the new INS flow, we prefer direct calls to guarded methods.
        """
        logger.info("[CHATWOOT] Legacy execute_action called. Skipping in Phase 2B.")
        return None
