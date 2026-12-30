# OneBank — Expanded MVP

Includes a dashboard, new education-loan enquiry workflow, existing-loan semester demand-letter record workflow, saved demo records, and placeholders for student/employee and other banking assistance modules.

## Run in GitHub Codespaces

Backend — Terminal 1:
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Frontend — Terminal 2:
```bash
cd frontend
npm install
npm run dev -- --hostname 0.0.0.0
```
Open port 3000 from the Codespaces Ports tab. API docs: port 8000 `/docs`.

## Important demo limitations
The education-loan form saves an enquiry locally; it does not apply to a bank. The demand-letter form saves metadata and a filename only; it does not upload the document or send it to a bank. No bank acknowledgement, approval, review or disbursement is real. There is no production authentication, per-user access control, secure document storage or live bank integration. Use fictional test data only.

Before a real pilot, obtain bank agreements and approved submission channels; implement managed authentication, consent, authorization, encrypted document storage, malware scanning, audit logs, privacy/retention controls, security testing and applicable Indian legal/regulatory review. Bank acknowledgement and loan decisions must come from the bank, not OneBank.
