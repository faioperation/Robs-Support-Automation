from enum import Enum
from typing import Optional, Dict, Any
from loguru import logger

class RefundDecision(str, Enum):
    ALLOW_REFUND = "ALLOW_REFUND"
    WAIT_FOR_TRACKING = "WAIT_FOR_TRACKING"
    WAIT_FOR_DELIVERY = "WAIT_FOR_DELIVERY"
    DENY = "DENY"

class RefundRuleEngine:
    """
    Deterministic engine for deciding refund eligibility.
    """
    
    def evaluate(
        self, 
        intent: str, 
        option_selected: Optional[str] = None,
        tracking_number: Optional[str] = None,
        delivery_status: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Evaluates refund eligibility based on structured inputs.
        """
        logger.info(f"Evaluating refund rules: intent={intent}, tracking={tracking_number}, status={delivery_status}")

        if intent.upper() != "REFUND":
            logger.debug("Intent is not REFUND, skipping refund evaluation.")
            return {"decision": RefundDecision.DENY, "reason": "Intent is not a refund request."}

        # Rule 1: Missing tracking number for physical products (hypothetical option)
        if option_selected == "PHYSICAL_PRODUCT" and not tracking_number:
            logger.info("Refund on hold: Waiting for tracking number.")
            return {
                "decision": RefundDecision.WAIT_FOR_TRACKING, 
                "reason": "Tracking number is required for physical product refunds."
            }

        # Rule 2: Product not delivered yet
        if tracking_number and delivery_status != "DELIVERED":
            logger.info("Refund on hold: Waiting for delivery.")
            return {
                "decision": RefundDecision.WAIT_FOR_DELIVERY, 
                "reason": "Refund cannot be processed until the product is marked as DELIVERED."
            }

        # Rule 3: Direct digital refund or delivered physical product
        logger.success("Refund criteria met.")
        return {
            "decision": RefundDecision.ALLOW_REFUND, 
            "reason": "All criteria met for refund processing."
        }
