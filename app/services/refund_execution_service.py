from typing import Dict, Any, Set, Optional
from loguru import logger
from app.integrations.clickbank.client import ClickBankClient
from app.rules.refund_rules import RefundDecision

class RefundExecutionService:
    """
    Service responsible for executing deterministic refund actions in ClickBank.
    Includes safety checks to prevent duplicate executions.
    """
    def __init__(self, clickbank_client: ClickBankClient):
        self.clickbank_client = clickbank_client
        # In-memory safety check to prevent duplicate refunds in the same session
        self._executed_receipts: Set[str] = set()

    async def execute_refund_workflow(self, processor_output: Dict[str, Any]) -> Dict[str, Any]:
        """
        [LEGACY] Executes a refund based on the processor output for polled tickets.
        Only executes if the decision is ALLOW_REFUND.
        """
        receipt_id = processor_output.get("receipt_id") or processor_output.get("ticketId")
        decision = processor_output.get("refund_decision")
        
        if not receipt_id:
            logger.error("No receipt ID found in processor output.")
            return {"status": "ERROR", "message": "Missing receipt_id"}

        logger.info(f"Checking refund workflow for receipt {receipt_id}. Decision: {decision}")

        if decision != RefundDecision.ALLOW_REFUND:
            logger.debug(f"Refund not allowed for receipt {receipt_id}. Decision was {decision}")
            return {"status": "SKIPPED", "message": f"Refund not allowed: {decision}"}

        # Safety Check: Duplicate Detection
        if receipt_id in self._executed_receipts:
            logger.warning(f"DUPLICATE PREVENTED: Refund for {receipt_id} already executed in this session.")
            return {"status": "DUPLICATE", "message": "Refund already processed."}

        try:
            # Execute the refund
            result = await self.clickbank_client.execute_refund(receipt_id)
            
            # Record execution
            self._executed_receipts.add(receipt_id)
            
            logger.success(f"Successfully executed refund for receipt {receipt_id}")
            return {"status": "SUCCESS", "details": result}

        except Exception as e:
            logger.error(f"Failed to execute refund for {receipt_id}: {str(e)}")
            return {"status": "FAILED", "error": str(e)}

    async def execute_refund_if_allowed(self, processor_output: Dict[str, Any], router_decision: str) -> Dict[str, Any]:
        """
        [STEP 3B] Guarded refund execution logic.
        Strictly follows safety, idempotency, and deterministic rules.
        """
        receipt_id = processor_output.get("receipt_id") or processor_output.get("ticketId")
        metadata = processor_output.get("metadata", {})
        source = metadata.get("source")
        raw_payload = metadata.get("raw_payload", {})
        transaction_type = raw_payload.get("transactionType")

        logger.info(f"[REFUND EXECUTION] Evaluation started for receipt={receipt_id}, decision={router_decision}")

        # 1. Decision Check
        if router_decision != "QUEUE_REFUND":
            logger.info(f"[REFUND EXECUTION] Skipped (decision={router_decision})")
            return {"status": "SKIPPED", "reason": f"Router decision was {router_decision}"}

        # 2. Source & Type Check (Guardrails)
        if source != "CLICKBANK_INS":
            logger.warning(f"[REFUND EXECUTION] Skipped (source={source} is not CLICKBANK_INS)")
            return {"status": "SKIPPED", "reason": "Not from INS source"}

        if transaction_type != "REFUND_REQUESTED":
            logger.warning(f"[REFUND EXECUTION] Skipped (transactionType={transaction_type} is not REFUND_REQUESTED)")
            return {"status": "SKIPPED", "reason": "Not a REFUND_REQUESTED event"}

        # 3. Idempotency Check
        if receipt_id in self._executed_receipts:
            logger.warning(f"[REFUND EXECUTION] Skipped (duplicate receipt: {receipt_id})")
            return {"status": "SKIPPED", "reason": "Duplicate execution prevented"}

        # 4. Final Execution (Mocked)
        try:
            logger.info(f"[REFUND EXECUTION] Approved refund for receipt={receipt_id}")
            
            # Record execution immediately to prevent race conditions during async calls
            self._executed_receipts.add(receipt_id)
            
            # Calling the mocked client
            result = await self.clickbank_client.execute_refund(receipt_id)
            
            logger.success(f"[REFUND EXECUTION] MOCK refund executed for receipt={receipt_id}")
            return {"status": "SUCCESS", "details": result}

        except Exception as e:
            logger.error(f"[REFUND EXECUTION] Failed for {receipt_id}: {str(e)}")
            return {"status": "FAILED", "error": str(e)}

    async def execute_partial_refund(self, receipt_id: str, amount: float) -> Dict[str, Any]:
        """
        Executes a partial refund manually if required.
        """
        logger.info(f"Manual execution: Partial refund for {receipt_id} (Amount: {amount})")
        return await self.clickbank_client.execute_refund(receipt_id, amount=amount)

    async def mark_return_received(self, receipt_id: str) -> Dict[str, Any]:
        """
        Marks a return as received in ClickBank.
        """
        logger.info(f"Manual execution: Marking return received for {receipt_id}")
        return await self.clickbank_client.mark_return_received(receipt_id)

# Example Usage (Mocked)
# async def example():
#     client = ClickBankClient()
#     service = RefundExecutionService(clickbank_client=client)
#     mock_processor_output = {
#         "ticketId": "TK-123",
#         "receipt_id": "RECEIPT-888",
#         "refund_decision": RefundDecision.ALLOW_REFUND
#     }
#     result = await service.execute_refund_workflow(mock_processor_output)
#     print(result)
