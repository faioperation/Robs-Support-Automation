from datetime import datetime
from typing import Dict, Any
from loguru import logger
from app.rules.refund_rules import RefundDecision

class DecisionRouter:
    """
    Service responsible for deciding the next system action based on processor output.
    INTENTIONALLY SAFE: This service only makes decisions and performs no execution.
    """
    
    def route(self, processor_output: Dict[str, Any]) -> Dict[str, Any]:
        """
        Takes the output of TicketProcessor and routes it to a decided system action.
        """
        ticket_id = processor_output.get("ticketId", "UNKNOWN")
        receipt_id = processor_output.get("receipt_id", "UNKNOWN")
        intent = processor_output.get("intent", "UNKNOWN")
        rule_decision = str(processor_output.get("refund_decision", "N/A"))
        action = processor_output.get("action", "WAIT")
        
        logger.info(f"DecisionRouter received processor output for ticket {ticket_id}")

        # 1. Decision Logic
        router_decision = "LOG_ONLY"

        if action == "ESCALATE":
            router_decision = "QUEUE_ESCALATION"
        elif action == "REFUND_PENDING_APPROVAL" and processor_output.get("refund_decision") == RefundDecision.ALLOW_REFUND:
            router_decision = "QUEUE_REFUND"
        
        logger.info(f"DecisionRouter selected action={router_decision} for ticket {ticket_id}")

        # 2. Enrich Output contract
        enriched_output = {
            "ticketId": ticket_id,
            "receiptId": receipt_id,
            "intent": intent,
            "rule_decision": rule_decision,
            "router_decision": router_decision,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "metadata": {
                "original_action": action,
                "context": "Step 3A - Decision Routing (Safe/No-Execution)"
            }
        }

        logger.success(f"DecisionRouter completed safely (no execution) for ticket {ticket_id}")
        return enriched_output
