# ClaimBack

Multi-agent AI system that helps Indian consumers recover money from failed transactions, missing refunds and similar disputes. It classifies the dispute, extracts evidence, cites applicable consumer law, drafts the complaint, tracks the case, proposes escalation and verifies the refund.

## Stack
Next.js + Tailwind (frontend), FastAPI (backend), Python agent modules (Claude API), shared Pydantic contracts.

## Repo layout
```
frontend/   Next.js app (Person A)
backend/    FastAPI, case store, orchestrator (Person B)
agents/     intake, evidence, policy, claim, escalation (Person C)
shared/     schemas.py, the contract between all three
docs/       API.md, WORKFLOW.md
```

## Run the backend
```
python -m venv venv
venv\Scripts\activate        # Windows (macOS/Linux: source venv/bin/activate)
pip install -r backend/requirements.txt
copy .env.example .env       # then fill in values
uvicorn backend.main:app --reload
```
Open http://localhost:8000/docs and try `POST /cases`.

## Run the frontend
```
cd frontend
npx create-next-app@latest .   # first time only
npm run dev
```

## Status
Agents are stubs returning plausible data so the whole flow works end to end. See `docs/WORKFLOW.md` for who replaces what.
