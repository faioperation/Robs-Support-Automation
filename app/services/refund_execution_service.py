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
        Executes a refund based on the processor output.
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
