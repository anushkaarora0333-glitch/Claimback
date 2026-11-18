"""
ORCHESTRATOR  (owner: Person B)

Owns case state. Calls the agents in order and records a timeline event for each,
which the frontend shows as the visible agent activity feed.
Later: swap this linear pipeline for LangGraph if you want conditional branching.
"""
from agents import claim, escalation, evidence, intake, policy
from shared.schemas import Case, CaseStatus, TimelineEvent


def _log(case: Case, agent: str, message: str) -> None:
    case.timeline.append(TimelineEvent(agent=agent, message=message))


def analyze_case(case: Case) -> Case:
    """Run intake -> evidence -> policy -> claim. Safe to call again after new evidence arrives."""
    if case.intake is None:
        case.intake = intake.run(case.description)
        _log(case, "intake", f"Classified as {case.intake.dispute_type.value}")

    case.evidence = evidence.analyze(case)
    _log(case, "evidence", f"Evidence readiness: {case.evidence.readiness}")

    case.policy = policy.lookup(case)
    _log(case, "policy", f"Found {len(case.policy.citations)} applicable provisions")

    case.claim = claim.draft(case)
    case.amount_claimed = case.claim.amount
    _log(case, "claim", f"Drafted claim for Rs {case.claim.amount:,.0f}")

    case.status = CaseStatus.NEEDS_EVIDENCE if case.evidence.missing else CaseStatus.READY
    return case


def file_case(case: Case) -> Case:
    # NOTE: we do not actually submit to merchants. The user sends the drafted complaint.
    case.status = CaseStatus.FILED
    _log(case, "system", f"Claim marked as filed with {case.claim.submit_to if case.claim else 'merchant'}")
    return case


def handle_merchant_response(case: Case, accepted: bool, message: str) -> Case:
    if accepted:
        case.status = CaseStatus.UNDER_REVIEW
        _log(case, "negotiation", "Merchant accepted; waiting for refund to arrive")
        return case
    # Compute the proposal BEFORE changing status: next_step reads the current status.
    plan = escalation.next_step(case)
    case.status = CaseStatus.REJECTED
    _log(case, "negotiation", f"Merchant rejected: {message}")
    case.escalation = plan
    _log(case, "escalation", f"Recommended: {case.escalation.recommended.channel}")
    return case


def escalate(case: Case) -> Case:
    """User approves the proposed escalation. If none was proposed yet, compute one."""
    if case.escalation is None:
        case.escalation = escalation.next_step(case)
    case.status = CaseStatus.ESCALATED
    _log(case, "escalation", f"Escalated to {case.escalation.recommended.channel}")
    return case


def verify_refund(case: Case, amount_received: float) -> Case:
    """Resolution step: only mark resolved when the user confirms money actually arrived."""
    case.amount_recovered = amount_received
    case.status = CaseStatus.RESOLVED if amount_received >= case.amount_claimed > 0 else CaseStatus.UNDER_REVIEW
    _log(case, "resolution", f"Verified Rs {amount_received:,.0f} received of Rs {case.amount_claimed:,.0f} claimed")
    return case
