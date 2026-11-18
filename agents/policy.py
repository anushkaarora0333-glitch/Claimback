"""
POLICY / LIABILITY AGENT  (owner: Person C)

Contract: lookup(case: Case) -> PolicyResult
Real version: retrieve from a small curated knowledge base (Consumer Protection Act 2019,
E-Commerce Rules 2020, RBI failed-transaction TAT rules) and cite real sections only.
Verify every citation against the source text before shipping it.
"""
from shared.schemas import Case, PolicyCitation, PolicyResult


def lookup(case: Case) -> PolicyResult:
    merchant = (case.intake.merchant if case.intake else None) or "the seller"
    return PolicyResult(
        citations=[
            PolicyCitation(
                source="Consumer Protection (E-Commerce) Rules, 2020",
                summary="E-commerce entities must have a grievance officer and acknowledge complaints within 48 hours.",
            ),
            PolicyCitation(
                source="Consumer Protection Act, 2019",
                summary="Consumers can seek refunds for deficiency in service via Consumer Commissions.",
            ),
        ],
        responsible_party=merchant,
        reasoning="STUB: replace with retrieval-backed reasoning.",
    )
