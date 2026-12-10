"""Reconciliation business logic — CRUD + variance analytics."""
from datetime import datetime

from database import get_connection, with_transaction
from models.base import next_recon_ref


def list_reconciliations(status=None):
    sql = "SELECT * FROM reconciliations WHERE 1=1"
    params = []
    if status:
        sql += " AND status = ?"
        params.append(status)
    sql += " ORDER BY recon_date DESC, id DESC"
    with get_connection() as conn:
        return conn.execute(sql, params).fetchall()


def add_reconciliation(recon_date, source_system, target_system,
                       records_source, records_target, reviewed_by, notes=""):
    if not source_system or not target_system:
        return False, "Source and target systems are required."
    try:
        variance = int(records_target) - int(records_source)
        status = "Balanced" if variance == 0 else ("Warning" if abs(variance) < 20 else "Discrepancy")
        with with_transaction() as cur:
            ref = next_recon_ref(cur)
            cur.execute(
                """INSERT INTO reconciliations
                   (recon_ref, recon_date, source_system, target_system,
                    records_source, records_target, variance, status, reviewed_by, notes, created_at)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                (ref, recon_date, source_system, target_system,
                 int(records_source), int(records_target), variance, status,
                 reviewed_by, notes, datetime.utcnow().isoformat(timespec="seconds")),
            )
        return True, f"Recon {ref} complete — variance {variance} ({status})."
    except Exception as exc:
        return False, f"Error: {exc}"


def dashboard_stats():
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM reconciliations").fetchone()[0]
        balanced = conn.execute("SELECT COUNT(*) FROM reconciliations WHERE status = 'Balanced'").fetchone()[0]
        warning = conn.execute("SELECT COUNT(*) FROM reconciliations WHERE status = 'Warning'").fetchone()[0]
        discrepancy = conn.execute("SELECT COUNT(*) FROM reconciliations WHERE status = 'Discrepancy'").fetchone()[0]
        recent = conn.execute(
            "SELECT recon_date, variance, status FROM reconciliations ORDER BY recon_date DESC LIMIT 30"
        ).fetchall()
    return {
        "total": total,
        "balanced": balanced,
        "warning": warning,
        "discrepancy": discrepancy,
        "recent": [dict(r) for r in recent],
    }
