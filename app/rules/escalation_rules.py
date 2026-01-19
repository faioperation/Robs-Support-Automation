import re
from typing import List, Dict, Any
from loguru import logger

class EscalationRuleEngine:
    """
    Deterministic engine for detecting conditions requiring human review.
    """
    
    # Simple patterns for escalation
    AGGRESSIVE_PATTERNS = [
        r"\b(scam|fraud|stole|robbed|police|lawyer|sue|legal)\b",
        r"(?i)SHOUTING|READY TO FIGHT|TERRIBLE SERVICE"
    ]

    def should_escalate(self, ticket_text: str, data_consistency: bool = True) -> Dict[str, Any]:
        """
        Check if the ticket requires human intervention.
        """
        logger.info("Checking escalation rules...")
        
        reasons = []

        # Rule 1: Aggressive language or legal threats
        for pattern in self.AGGRESSIVE_PATTERNS:
            if re.search(pattern, ticket_text, re.IGNORECASE):
                reasons.append(f"Aggressive or legal language detected: '{pattern}'")

        # Rule 2: Data inconsistency (passed as flag for demo)
        if not data_consistency:
            reasons.append("Inconsistent data between ticket and system records.")

        # Rule 3: Lengthy or complex tickets (stub)
        if len(ticket_text) > 2000:
            reasons.append("Ticket text is exceptionally long.")

        if reasons:
            logger.warning(f"Escalation required! Reasons: {reasons}")
            return {"escalate": True, "reasons": reasons}

        logger.info("No escalation triggers found.")
        return {"escalate": False, "reasons": []}
