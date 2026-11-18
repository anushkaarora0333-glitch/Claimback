"""
INTAKE AGENT  (owner: Person C)

Contract: run(description: str) -> IntakeResult
Replace the stub body with an LLM call that classifies the dispute, pulls out the
merchant and amount, and lists clarifying questions in `missing_info`.
"""
from shared.schemas import DisputeType, IntakeResult


def run(description: str) -> IntakeResult:
    text = description.lower()
    merchant = "Amazon" if "amazon" in text else None
    dispute = DisputeType.ECOMMERCE_REFUND if "refund" in text else DisputeType.OTHER
    if "upi" in text:
        dispute = DisputeType.FAILED_UPI
    return IntakeResult(
        dispute_type=dispute,
        merchant=merchant,
        amount=None,
        summary=description.strip(),
        missing_info=["What was the order amount?", "Upload the order invoice or cancellation email."],
    )
