import sqlite3
import os
from contextlib import contextmanager

DB_PATH = os.path.join("data", "mascom.db")


def get_connection():
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA busy_timeout = 5000;")
    return conn


@contextmanager
def with_transaction():
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("BEGIN")
        yield cur
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    with get_connection() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            full_name TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('Intern','Business Support Officer','Team Lead','Manager')),
            email TEXT,
            password_hash TEXT,
            is_active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS kyc_queries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_ref TEXT NOT NULL UNIQUE,
            customer_msisdn TEXT NOT NULL,
            customer_name TEXT,
            id_type TEXT CHECK(id_type IN ('Omang','Passport','Driver Licence')),
            id_number TEXT,
            category TEXT NOT NULL,
            platform TEXT NOT NULL,
            priority TEXT NOT NULL CHECK(priority IN ('P1-Critical','P2-High','P3-Medium','P4-Low')),
            status TEXT NOT NULL CHECK(status IN ('Open','In Progress','Pending Customer','Escalated','Resolved','Closed')),
            assigned_to TEXT,
            description TEXT,
            resolution_note TEXT,
            sla_breached INTEGER NOT NULL DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            resolved_at TEXT,
            photo_filename TEXT,
            photo_hash TEXT
        );

        CREATE TABLE IF NOT EXISTS kyc_platforms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            status TEXT NOT NULL CHECK(status IN ('Operational','Degraded','Down','Maintenance')),
            uptime_target REAL NOT NULL DEFAULT 99.9,
            uptime_actual REAL NOT NULL DEFAULT 100.0,
            last_incident_at TEXT,
            notes TEXT,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS qa_tests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            test_ref TEXT NOT NULL UNIQUE,
            platform TEXT NOT NULL,
            test_name TEXT NOT NULL,
            test_type TEXT NOT NULL CHECK(test_type IN ('Functional','Regression','UAT','Smoke','Performance','Security')),
            result TEXT NOT NULL CHECK(result IN ('Pass','Fail','Blocked','Skipped')),
            severity TEXT CHECK(severity IN ('Critical','High','Medium','Low')),
            tester TEXT,
            executed_at TEXT DEFAULT CURRENT_TIMESTAMP,
            notes TEXT
        );

        CREATE TABLE IF NOT EXISTS reconciliations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recon_ref TEXT NOT NULL UNIQUE,
            recon_date TEXT NOT NULL,
            source_system TEXT NOT NULL,
            target_system TEXT NOT NULL,
            records_source INTEGER NOT NULL,
            records_target INTEGER NOT NULL,
            variance INTEGER NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('Balanced','Warning','Discrepancy')),
            reviewed_by TEXT,
            notes TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS sla_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_ref TEXT NOT NULL,
            ticket_type TEXT NOT NULL CHECK(ticket_type IN ('KYC','QA','Complaint','Recon')),
            priority TEXT NOT NULL CHECK(priority IN ('P1-Critical','P2-High','P3-Medium','P4-Low')),
            response_due TEXT NOT NULL,
            resolution_due TEXT NOT NULL,
            responded_at TEXT,
            resolved_at TEXT,
            breached INTEGER NOT NULL DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS escalations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_ref TEXT NOT NULL,
            tier INTEGER NOT NULL CHECK(tier BETWEEN 1 AND 4),
            from_role TEXT NOT NULL,
            to_role TEXT NOT NULL,
            reason TEXT NOT NULL,
            resolved INTEGER NOT NULL DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            resolved_at TEXT
        );

        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_msisdn TEXT,
            channel TEXT CHECK(channel IN ('Call Center','Email','Walk-in','MySpache App','Social Media','Retail Store')),
            category TEXT,
            nps_score INTEGER CHECK(nps_score BETWEEN 0 AND 10),
            csat_score INTEGER CHECK(csat_score BETWEEN 1 AND 5),
            verbatim TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS software_dev_tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_ref TEXT NOT NULL UNIQUE,
            title TEXT NOT NULL,
            description TEXT,
            board_status TEXT NOT NULL CHECK(board_status IN ('To Do','In Progress','In Review','Done')),
            pr_ref TEXT,
            deploy_env TEXT CHECK(deploy_env IN ('Dev','Staging','Production')),
            bug_ref TEXT,
            assigned_to TEXT,
            priority TEXT CHECK(priority IN ('Critical','High','Medium','Low')),
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            action TEXT NOT NULL,
            entity TEXT,
            entity_id TEXT,
            detail TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE INDEX IF NOT EXISTS idx_kyc_msisdn ON kyc_queries(customer_msisdn);
        CREATE INDEX IF NOT EXISTS idx_kyc_status ON kyc_queries(status);
        CREATE INDEX IF NOT EXISTS idx_kyc_created ON kyc_queries(created_at);
        CREATE INDEX IF NOT EXISTS idx_qa_platform ON qa_tests(platform);
        CREATE INDEX IF NOT EXISTS idx_recon_date ON reconciliations(recon_date);
        CREATE INDEX IF NOT EXISTS idx_sla_ticket ON sla_events(ticket_ref);
        CREATE INDEX IF NOT EXISTS idx_esc_ticket ON escalations(ticket_ref);
        CREATE INDEX IF NOT EXISTS idx_feedback_created ON feedback(created_at);
        CREATE INDEX IF NOT EXISTS idx_dev_board ON software_dev_tasks(board_status);
        CREATE INDEX IF NOT EXISTS idx_audit_created ON audit_log(created_at);
        """)
        conn.commit()
