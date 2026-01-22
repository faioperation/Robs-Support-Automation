from typing import Dict, Any, Optional
from loguru import logger

from app.ai.analyzer import TicketAnalyzer
from app.ai.responder import TicketResponder
from app.rules.refund_rules import RefundRuleEngine, RefundDecision
from app.rules.escalation_rules import EscalationRuleEngine

class TicketProcessor:
    """
    Orchestrator service that connects AI analysis, rule engines, and response generation.
    """
    def __init__(
        self,
        analyzer: TicketAnalyzer,
        responder: TicketResponder,
        refund_engine: RefundRuleEngine,
        escalation_engine: EscalationRuleEngine
    ):
        self.analyzer = analyzer
        self.responder = responder
        self.refund_engine = refund_engine
        self.escalation_engine = escalation_engine

    async def process_ticket(self, ticket: Dict[str, Any]) -> Dict[str, Any]:
        """
        Orchestrates the full processing flow for a single ticket.
        """
        ticket_id = ticket.get("ticketId", "UNKNOWN")
        ticket_text = ticket.get("text", "")
        
        logger.info(f"--- Processing Ticket: {ticket_id} ---")

        # 1. Escallation Check (Deterministic Rules)
        logger.info(f"Step 1: Checking escalation rules for ticket {ticket_id}")
        # Assuming data_consistency is True for now, but could be passed from ticket meta
        escalation_result = self.escalation_engine.should_escalate(
            ticket_text, 
            data_consistency=ticket.get("data_consistency", True)
        )
        
        if escalation_result.get("escalate"):
            logger.warning(f"Ticket {ticket_id} flagged for escalation. Reasons: {escalation_result.get('reasons')}")
            return {
                "ticketId": ticket_id,
                "action": "ESCALATE",
                "reasons": escalation_result.get("reasons"),
                "details": "Human review required due to escalation triggers."
            }

        # 2. Intent Analysis (AI Layer)
        logger.info(f"Step 2: Analyzing intent for ticket {ticket_id}")
        intent = await self.analyzer.analyze_intent(ticket_text)
        logger.info(f"Identified intent for {ticket_id}: {intent}")

        # 3. Refund Eligibility (Deterministic Rules)
        # We only evaluate refund rules if the AI detected a REFUND intent
        refund_decision_data = {"decision": RefundDecision.DENY, "reason": "Not a refund request."}
        if intent == "REFUND":
            logger.info(f"Step 3: Evaluating refund eligibility for {ticket_id}")
            refund_decision_data = self.refund_engine.evaluate(
                intent=intent,
                option_selected=ticket.get("product_type"), # e.g. PHYSICAL_PRODUCT
                tracking_number=ticket.get("tracking_number"),
                delivery_status=ticket.get("delivery_status")
            )
            logger.info(f"Refund decision for {ticket_id}: {refund_decision_data['decision']}")

        # 4. Response Generation (AI Layer)
        # Generate a response based on the intent and the original text
        logger.info(f"Step 4: Generating AI response for ticket {ticket_id}")
        ai_response = await self.responder.generate_response(ticket_text, intent)

        # 5. Final Action Determination
        final_action = "RESPOND"
        if intent == "REFUND":
            decision = refund_decision_data["decision"]
            if decision == RefundDecision.ALLOW_REFUND:
                final_action = "REFUND_PENDING_APPROVAL" # In a real system, might be AUTO_REFUND
            elif decision in [RefundDecision.WAIT_FOR_TRACKING, RefundDecision.WAIT_FOR_DELIVERY]:
                final_action = "WAIT"
        
        result = {
            "ticketId": ticket_id,
            "receipt_id": ticket.get("receipt_id"), # Passthrough for DecisionRouter
            "intent": intent,
            "action": final_action,
            "refund_decision": refund_decision_data["decision"],
            "refund_reason": refund_decision_data["reason"],
            "proposed_response": ai_response,
            "metadata": ticket.get("metadata", {}) # Pass through source/payload for execution guards
        }

        logger.success(f"Successfully processed ticket {ticket_id}. Action: {final_action}")
        return result

    async def process_ins_event(self, normalized_event: Dict[str, Any]) -> Dict[str, Any]:
        """
        Converts a normalized INS event into a pseudo-ticket and processes it.
        """
        receipt_id = normalized_event.get("receipt_id", "UNKNOWN")
        event_type = normalized_event.get("event_type", "UNKNOWN")
        raw_payload = normalized_event.get("raw_payload", {})

        logger.info(f"--- Processing INS Event: {event_type} for Receipt: {receipt_id} ---")

        # Create Pseudo-Ticket
        # We derive a body/text because TicketProcessor expects 'text' for AI analysis
        pseudo_ticket = {
            "ticketId": f"INS-{receipt_id}",
            "text": f"INS Event: {event_type}. Transaction Type: {raw_payload.get('transactionType')}. Details: {raw_payload.get('itemTitle', 'No Title')}",
            "receipt_id": receipt_id,
            "event_type": event_type,
            "data_consistency": True, # INS events are generally trustworthy
            "metadata": {
                "source": "CLICKBANK_INS",
                "raw_payload": raw_payload
            }
        }

        # Reuse existing process_ticket logic
        return await self.process_ticket(pseudo_ticket)

# Example Usage (Mocked)
# async def example():
#     processor = TicketProcessor(
#         analyzer=TicketAnalyzer(),
#         responder=TicketResponder(),
#         refund_engine=RefundRuleEngine(),
#         escalation_engine=EscalationRuleEngine()
#     )
#     mock_ticket = {
#         "ticketId": "TK-101",
#         "text": "I want a refund for my order. It's too expensive.",
#         "product_type": "DIGITAL",
#         "data_consistency": True
#     }
#     result = await processor.process_ticket(mock_ticket)
#     print(result)
