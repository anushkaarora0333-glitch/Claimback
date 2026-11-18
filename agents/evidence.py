"""
EVIDENCE AGENT  (owner: Person C)

Contract: analyze(case: Case) -> EvidenceResult
Real version: send uploaded screenshots/PDFs to a vision-capable model, extract order id,
amount, dates, and flag what is missing. Never invent evidence the user did not provide.
"""
from shared.schemas import Case, EvidenceItem, EvidenceResult


def analyze(case: Case) -> EvidenceResult:
    prior = case.evidence.items if case.evidence else []
    amount = case.intake.amount if case.intake else None
    missing = []
    if not prior:
        missing.append("order invoice or confirmation")
    if amount is None:
        missing.append("order amount")
    readiness = "strong" if prior and amount else ("moderate" if prior or amount else "weak")
    return EvidenceResult(
        items=prior,
        missing=missing,
        readiness=readiness,
        derived_amount=amount,
        amount_source="stated by user" if amount else None,
    )
