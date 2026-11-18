"""
FASTAPI APP  (owner: Person B)
Run from the repo root:  uvicorn backend.main:app --reload
Docs UI: http://localhost:8000/docs
"""
import os
from uuid import uuid4

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend import orchestrator, store
from shared.schemas import (AddEvidenceRequest, Case, CreateCaseRequest, EvidenceItem,
                            MerchantResponseRequest, TimelineEvent, UpdateCaseRequest,
                            VerifyRefundRequest)

load_dotenv()
app = FastAPI(title="ClaimBack API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _case_or_404(case_id: str) -> Case:
    case = store.get(case_id)
    if not case:
        raise HTTPException(404, "Case not found")
    return case


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/cases", response_model=Case)
def create_case(req: CreateCaseRequest):
    case = Case(id=f"CB-{uuid4().hex[:6].upper()}", description=req.description)
    case.timeline.append(TimelineEvent(agent="user", message="Case created"))
    return store.save(orchestrator.analyze_case(case))


@app.get("/cases", response_model=list[Case])
def list_cases():
    return store.list_all()


@app.get("/cases/{case_id}", response_model=Case)
def get_case(case_id: str):
    return _case_or_404(case_id)


@app.post("/cases/{case_id}/evidence", response_model=Case)
def add_evidence(case_id: str, req: AddEvidenceRequest):
    case = _case_or_404(case_id)
    item = EvidenceItem(id=f"E{len(case.evidence.items) + 1 if case.evidence else 1}", filename=req.filename,
                        extracted={"text": req.text_content} if req.text_content else {})
    if case.evidence is None:
        orchestrator.analyze_case(case)
    case.evidence.items.append(item)
    case.timeline.append(TimelineEvent(agent="user", message=f"Added evidence: {req.filename}"))
    return store.save(orchestrator.analyze_case(case))


@app.post("/cases/{case_id}/details", response_model=Case)
def update_details(case_id: str, req: UpdateCaseRequest):
    """User answers the intake agent's questions (amount, merchant). Re-runs the analysis."""
    case = _case_or_404(case_id)
    if req.amount is not None:
        case.intake.amount = req.amount
    if req.merchant:
        case.intake.merchant = req.merchant
    case.timeline.append(TimelineEvent(agent="user", message="Updated case details"))
    return store.save(orchestrator.analyze_case(case))


@app.post("/cases/{case_id}/file", response_model=Case)
def file_case(case_id: str):
    return store.save(orchestrator.file_case(_case_or_404(case_id)))


@app.post("/cases/{case_id}/merchant-response", response_model=Case)
def merchant_response(case_id: str, req: MerchantResponseRequest):
    """Simulated merchant reply (clearly labeled as a simulation in the UI)."""
    case = _case_or_404(case_id)
    return store.save(orchestrator.handle_merchant_response(case, req.accepted, req.message))


@app.post("/cases/{case_id}/escalate", response_model=Case)
def escalate(case_id: str):
    return store.save(orchestrator.escalate(_case_or_404(case_id)))


@app.post("/cases/{case_id}/verify-refund", response_model=Case)
def verify_refund(case_id: str, req: VerifyRefundRequest):
    return store.save(orchestrator.verify_refund(_case_or_404(case_id), req.amount_received))
