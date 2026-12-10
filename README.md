# Telco KYC & Business Support Portal

A Streamlit application that models the workflows of a business support / operations environment in a telecommunications context — KYC technical queries, digital KYC platform support, QA testing, reconciliations, SLA & escalation management, customer experience tracking, and software development tracking.

> **Note:** This app uses synthetic data only. It is not affiliated with, endorsed by, or produced for any company.

---

## What is inside

- **7 pages** — Dashboard, KYC Queries, Digital KYC, QA Testing, Reconciliations, SLA & Escalation, Customer Experience, Software Development
- **Role-based views** — Intern, Officer, Team Lead, Manager
- **Synthetic demo data** — Omang / Passport / Driver Licence IDs, +267 MSISDNs, Pula currency, simulated KYC tickets, QA results, reconciliation variances, SLA breaches, NPS/CSAT feedback, and a Kanban board for software development
- **SQLite backend** — auto-seeded on first run; resets on Streamlit Cloud cold start (by design — nothing sensitive is stored)

---

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open <http://localhost:8501>. Login with any demo account shown on the sign-in screen.

---

## Deploy

Deployed via Streamlit Community Cloud. Python 3.11 pinned in runtime.txt.
open https://telco-kyc-support.streamlit.app/ 

---

## License

MIT — free to read, copy patterns from, and learn from.
