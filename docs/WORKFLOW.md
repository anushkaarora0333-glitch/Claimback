# Team workflow

## Ownership
| Person | Folder | First tasks |
|---|---|---|
| A: Frontend | `frontend/` | `npx create-next-app@latest frontend` (TypeScript + Tailwind), build the 6 screens from Figma against `mock/case.json` |
| B: Backend | `backend/` | Swap in-memory store for SQLite, add a scheduler for follow-up deadlines, file upload endpoint |
| C: Agents | `agents/` | Replace stubs with Claude API calls, build the consumer-law knowledge base, evidence extraction from images |

`shared/schemas.py` is owned by everyone. Change it only through a PR that all three approve.

## Git rules
- `main` always runs. Protect it in GitHub settings (require pull request).
- One branch per task: `frontend/landing`, `agents/intake-llm`, `backend/sqlite`.
- Small PRs, reviewed by one other person, merged daily if possible.
- `git pull origin main` before you start each day.
- Never commit `.env`. Share keys privately, each person uses their own.

## Integration checkpoints
1. Day 3 or halfway: frontend shows a case created through the real API with stub agents.
2. Then replace stubs one agent at a time; the contract means nothing else breaks.

## Honesty rules (matters for the resume)
- Do not fake the merchant's reply as real. Label simulated steps in the UI.
- Replace invented stats on the landing page with real eval results or label them demo data.
- Verify every legal citation against the source before shipping it.
