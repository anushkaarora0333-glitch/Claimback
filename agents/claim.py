"""
CLAIM AGENT  (owner: Person C)

Contract: draft(case: Case) -> ClaimDraft
Builds the complaint text from evidence + policy. It only DRAFTS. The user sends it.
"""
from shared.schemas import Case, ClaimDraft


def draft(case: Case) -> ClaimDraft:
    merchant = (case.intake.merchant if case.intake else None) or "Merchant"
    amount = (case.evidence.derived_amount if case.evidence else None) or 0.0
    cites = "; ".join(c.source for c in (case.policy.citations if case.policy else []))
    body = (
        f"Subject: Refund request\n\nDear {merchant} Grievance Officer,\n\n"
        f"{case.description}\n\nI request a refund of Rs {amount:,.0f}. "
        f"Relevant provisions: {cites or 'to be added'}.\n\nRegards"
    )
    return ClaimDraft(
        subject=f"Refund request - Rs {amount:,.0f}",
        body=body,
        amount=amount,
        submit_to=f"{merchant} Grievance Officer",
        attachments=[i.id for i in (case.evidence.items if case.evidence else [])],
    )
