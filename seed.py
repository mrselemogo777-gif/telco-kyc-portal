"""Idempotent demo seed — realistic Mascom Business Support data."""
from datetime import datetime, timedelta
import random

from database import init_db, get_connection
from models import auth, kyc, qa, reconciliation as rec, software_dev as dev, cx

random.seed(42)  # deterministic seed for demos


def seed():
    init_db()

    with get_connection() as conn:
        if conn.execute("SELECT COUNT(*) FROM kyc_queries").fetchone()[0] > 0:
            print("Already seeded. Delete data/mascom.db to reset.")
            return

    print("Seeding users...")
    auth.ensure_users()

    print("Seeding KYC queries (60 tickets)...")
    _seed_kyc()

    print("Seeding QA tests (40 tests)...")
    _seed_qa()

    print("Seeding reconciliations (15 recons)...")
    _seed_recons()

    print("Seeding software dev tasks (12 tasks)...")
    _seed_dev()

    print("Seeding customer feedback (50 responses)...")
    _seed_feedback()

    print("Seed complete.")


def _seed_kyc():
    msisdns = [f"+267 7{random.randint(1,7)} {random.randint(100,999)} {random.randint(100,999)}" for _ in range(60)]
    names = ["T. Molefe", "K. Kgosi", "N. Dube", "L. Molefe", "S. Ndlovu", "M. Sebina",
             "P. Tlhalerwa", "R. Gabaitse", "B. Malema", "D. Nkosi", "K. Phiri", "M. Sekgoma"]
    categories = ["ID Verification Failure", "Document Mismatch", "Biometric Capture Error",
                  "Address Proof Rejected", "SIM Registration Block", "Duplicate KYC Profile",
                  "Data Sync Failure"]
    platforms = ["Digital KYC Portal", "MySpache KYC", "Agent KYC App", "Retail KYC Terminal"]
    priorities = ["P1-Critical", "P2-High", "P3-Medium", "P4-Low"]
    id_types = ["Omang", "Passport", "Driver Licence"]
    for i in range(60):
        msisdn = random.choice(msisdns)
        name = random.choice(names)
        id_type = random.choice(id_types)
        id_number = f"{random.randint(100000000, 999999999)}"
        cat = random.choice(categories)
        plat = random.choice(platforms)
        prio = random.choice(priorities)
        desc = f"Customer reported {cat.lower()} on {plat}."
        ok, msg = kyc.add_kyc_query(msisdn, name, id_type, id_number, cat, plat, prio, desc)
        if not ok:
            print(f"  KYC seed warning: {msg}")
        # randomize some statuses to Resolved / Closed
        if i % 3 == 0:
            ref = msg.split()[1].replace(".", "")
            kyc.update_kyc_status(ref, "Resolved", "Fixed by support.")


def _seed_qa():
    platforms = ["Digital KYC Portal", "MySpache KYC", "Agent KYC App", "Retail KYC Terminal"]
    tests = [
        ("Omang OCR accuracy", "Functional", "High"),
        ("Facial match threshold", "Functional", "Critical"),
        ("Regression suite v3.2", "Regression", "Medium"),
        ("API gateway latency", "Performance", "High"),
        ("ID document upload", "Functional", "Medium"),
        ("SIM swap ID verification", "Security", "Critical"),
        ("Address proof OCR", "Functional", "Medium"),
        ("Biometric retry flow", "Functional", "High"),
        ("Duplicate profile detection", "Regression", "High"),
        ("KYC data sync", "Regression", "Medium"),
    ]
    results = ["Pass", "Pass", "Pass", "Fail", "Pass", "Blocked", "Pass", "Fail", "Pass", "Pass"]
    testers = ["Thabo Molefe", "Naledi Moyo", "Kagiso Ndlovu"]
    for i in range(40):
        t_name, t_type, sev = random.choice(tests)
        result = random.choice(results)
        qa.add_qa_test(random.choice(platforms), t_name, t_type, result, sev, random.choice(testers))


def _seed_recons():
    sources = ["CRM", "Billing", "Digital KYC", "MySpache"]
    targets = ["Data Warehouse", "Core Network", "Finance Ledger"]
    reviewers = ["Thabo Molefe", "Naledi Moyo", "Kagiso Ndlovu"]
    for i in range(15):
        src = random.randint(10000, 50000)
        var = random.choice([0, 0, 0, 15, -22, 3, 45, -8])
        tgt = src + var
        date = (datetime.utcnow() - timedelta(days=i)).date().isoformat()
        rec.add_reconciliation(date, random.choice(sources), random.choice(targets),
                                src, tgt, random.choice(reviewers))


def _seed_dev():
    titles = [
        ("Fix Omang OCR accuracy issue", "High"),
        ("Add MySpache KYC retry button", "Medium"),
        ("Migrate reconciliation to new API", "Critical"),
        ("QA automation for regression suite", "Medium"),
        ("Customer feedback dashboard widget", "High"),
        ("Escalation notification emails", "Medium"),
        ("Improve SLA timer accuracy", "High"),
        ("Add NPS filter to CX page", "Low"),
        ("Dark mode for internal tools", "Low"),
        ("Bulk CSV export for KYC queries", "Medium"),
        ("Alerting on critical QA fails", "Critical"),
        ("Mobile responsive KYC form", "Medium"),
    ]
    assignees = ["Thabo Molefe", "Naledi Moyo", "Kagiso Ndlovu"]
    for title, prio in titles:
        ok, msg = dev.add_task(title, f"{title}. Tracked in sprint.", prio, random.choice(assignees))
        if ok and random.random() > 0.4:
            ref = msg.split()[1].replace(".", "")
            if random.random() > 0.5:
                dev.link_pr(ref, f"PR-2026-{random.randint(100, 999)}")
            if random.random() > 0.6:
                dev.record_deploy(ref, random.choice(["Dev", "Staging", "Production"]))
            if random.random() > 0.5:
                dev.record_bug_fix(ref, f"BUG-2026-{random.randint(100, 999)}")
            if random.random() > 0.5:
                dev.move_task(ref, random.choice(["In Progress", "In Review", "Done"]))


def _seed_feedback():
    channels = ["Call Center", "Email", "Walk-in", "MySpache App", "Social Media", "Retail Store"]
    categories = ["Network Quality", "Billing Dispute", "KYC Registration", "SIM Swap",
                  "Data Bundle", "Voice Service", "Customer Service", "MySpache"]
    verbatims = [
        "Very fast KYC, thanks!",
        "Great service overall",
        "Resolved eventually",
        "Took a while but fixed",
        "ID verification kept failing",
        "No response for days",
        "Excellent staff!",
        "Smooth, no issues",
        "Agent was very helpful",
        "Still waiting for callback",
        "Quick SIM swap, appreciated",
        "Data bundle ran out too fast",
    ]
    for i in range(50):
        channel = random.choice(channels)
        category = random.choice(categories)
        nps = random.choices([10, 9, 8, 7, 6, 5, 3, 0], weights=[15, 20, 15, 10, 10, 10, 10, 10])[0]
        csat = min(5, max(1, round(nps / 2))) if nps else 1
        verbatim = random.choice(verbatims) if random.random() > 0.3 else ""
        msisdn = f"+267 7{random.randint(1,7)} {random.randint(100,999)} {random.randint(100,999)}"
        cx.add_feedback(msisdn, channel, category, nps, csat, verbatim)


if __name__ == "__main__":
    seed()
