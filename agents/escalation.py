"""
ESCALATION AGENT  (owner: Person C)

Contract: next_step(case: Case) -> EscalationPlan
Timelines are ESTIMATES, label them as such in the UI. Consumer commission cases take months.
"""
from shared.schemas import Case, CaseStatus, EscalationPlan, EscalationStep


def next_step(case: Case) -> EscalationPlan:
    merchant = (case.intake.merchant if case.intake else None) or "Merchant"
    ladder = [
        EscalationStep(level=1, channel=f"{merchant} Grievance Officer",
                       why="First formal complaint, required before escalating.",
                       estimated_timeline="about 1-2 weeks"),
        EscalationStep(level=2, channel="National Consumer Helpline (1915 / INGRAM portal)",
                       why="Pre-litigation mediation with the company.",
                       estimated_timeline="several weeks"),
        EscalationStep(level=3, channel="Consumer Commission via e-Daakhil",
                       why="Formal legal route if mediation fails.",
                       estimated_timeline="months"),
    ]
    # Where is the case right now? Filed with the merchant = level 1. If already escalated,
    # it is at whatever level was recommended. The next step is one level above that.
    current = 1
    if case.status == CaseStatus.ESCALATED and case.escalation:
        current = case.escalation.recommended.level
    nxt = min(current + 1, len(ladder))
    return EscalationPlan(recommended=ladder[nxt - 1], ladder=ladder)
