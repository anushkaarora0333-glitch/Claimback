# API contract (Person A and B agree on this; change via PR)

Base URL: `http://localhost:8000`. Interactive docs at `/docs`. All bodies are JSON matching `shared/schemas.py`.

| Method | Path | Body | Returns |
|---|---|---|---|
| GET | `/health` | none | `{ok: true}` |
| POST | `/cases` | `CreateCaseRequest` | `Case` (runs intake, evidence, policy, claim) |
| GET | `/cases` | none | `Case[]` |
| GET | `/cases/{id}` | none | `Case` |
| POST | `/cases/{id}/evidence` | `AddEvidenceRequest` | `Case` (re-analyzed) |
| POST | `/cases/{id}/details` | `UpdateCaseRequest` | `Case` (user supplies amount/merchant, re-analyzed) |
| POST | `/cases/{id}/file` | none | `Case` (status `filed`) |
| POST | `/cases/{id}/merchant-response` | `MerchantResponseRequest` | `Case` (simulated reply) |
| POST | `/cases/{id}/escalate` | none | `Case` (status `escalated`) |
| POST | `/cases/{id}/verify-refund` | `VerifyRefundRequest` | `Case` (resolved if full amount received) |

## Frontend screen to endpoint map
1. Describe issue / Start My Claim: `POST /cases`
2. Case Analysis: render `case.evidence`, `case.amount_claimed`
3. File Claim: `POST /cases/{id}/file`
4. Update on Your Claim: `POST /cases/{id}/merchant-response` (demo) then render `case.escalation`
5. Review & Approve Escalation: `POST /cases/{id}/escalate`
6. Recovered: `POST /cases/{id}/verify-refund`, render `amount_claimed` vs `amount_recovered`

Frontend can start today using `frontend/mock/case.json`.
