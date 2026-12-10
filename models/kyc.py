"""KYC query business logic — CRUD + SLA wiring."""
from datetime import datetime
import hashlib
import os

from database import get_connection, with_transaction
from models.base import next_kyc_ref, sla_due


def list_kyc_queries(status=None, platform=None, priority=None, search=None):
    sql = "SELECT * FROM kyc_queries WHERE 1=1"
    params = []
    if status:
        sql += " AND status = ?"
        params.append(status)
    if platform:
        sql += " AND platform = ?"
        params.append(platform)
    if priority:
        sql += " AND priority = ?"
        params.append(priority)
    if search:
        sql += " AND (customer_msisdn LIKE ? OR ticket_ref LIKE ? OR customer_name LIKE ?)"
        like = f"%{search}%"
        params.extend([like, like, like])
    sql += " ORDER BY created_at DESC"
    with get_connection() as conn:
        return conn.execute(sql, params).fetchall()


def get_kyc_query(ticket_ref):
    with get_connection() as conn:
        return conn.execute("SELECT * FROM kyc_queries WHERE ticket_ref = ?", (ticket_ref,)).fetchone()




def save_uploaded_photo(uploaded_file, ticket_ref):
    """Persist uploaded file to data/uploads/ and return (filename, sha256_hash)."""
    if uploaded_file is None:
        return None, None
    os.makedirs(os.path.join("data", "uploads"), exist_ok=True)
    ext = (uploaded_file.name.rsplit(".", 1)[-1] or "bin").lower()
    safe_ext = ext if ext in ("jpg", "jpeg", "png", "pdf") else "bin"
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    filename = f"{ticket_ref}_{timestamp}.{safe_ext}"
    path = os.path.join("data", "uploads", filename)
    data = uploaded_file.getbuffer()
    with open(path, "wb") as f:
        f.write(data)
    sha = hashlib.sha256(data).hexdigest()
    return filename, sha


def add_kyc_query(customer_msisdn, customer_name, id_type, id_number,
                  category, platform, priority, description, assigned_to=None,
                  photo_filename=None, photo_hash=None):
    if not customer_msisdn or not category or not platform:
        return False, "MSISDN, category and platform are required."
    try:
        opened_at = datetime.utcnow()
        with with_transaction() as cur:
            ref = next_kyc_ref(cur)
            cur.execute(
                """INSERT INTO kyc_queries
                   (ticket_ref, customer_msisdn, customer_name, id_type, id_number,
                    category, platform, priority, status, assigned_to, description, created_at,
                    photo_filename, photo_hash)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (ref, customer_msisdn, customer_name, id_type, id_number,
                 category, platform, priority, "Open", assigned_to, description,
                 opened_at.isoformat(timespec="seconds"), photo_filename, photo_hash),
            )
            due = sla_due(priority, opened_at)
            cur.execute(
                """INSERT INTO sla_events
                   (ticket_ref, ticket_type, priority, response_due, resolution_due)
                   VALUES (?,?,?,?,?)""",
                (ref, "KYC", priority, due["response_due"], due["resolution_due"]),
            )
        return True, f"Ticket {ref} created."
    except Exception as exc:
        return False, f"Error: {exc}"


def update_kyc_status(ticket_ref, new_status, resolution_note=None):
    valid = ["Open", "In Progress", "Pending Customer", "Escalated", "Resolved", "Closed"]
    if new_status not in valid:
        return False, f"Invalid status: {new_status}"
    try:
        with with_transaction() as cur:
            row = cur.execute("SELECT priority FROM kyc_queries WHERE ticket_ref = ?", (ticket_ref,)).fetchone()
            if not row:
                return False, f"Ticket {ticket_ref} not found."
            resolved_at = datetime.utcnow().isoformat(timespec="seconds") if new_status in ("Resolved", "Closed") else None
            cur.execute(
                "UPDATE kyc_queries SET status = ?, resolution_note = ?, resolved_at = ? WHERE ticket_ref = ?",
                (new_status, resolution_note, resolved_at, ticket_ref),
            )
            if resolved_at:
                cur.execute("UPDATE sla_events SET resolved_at = ? WHERE ticket_ref = ?", (resolved_at, ticket_ref))
        return True, f"Ticket {ticket_ref} updated to {new_status}."
    except Exception as exc:
        return False, f"Error: {exc}"


def dashboard_stats():
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM kyc_queries").fetchone()[0]
        open_ct = conn.execute(
            "SELECT COUNT(*) FROM kyc_queries WHERE status IN ('Open','In Progress','Pending Customer','Escalated')"
        ).fetchone()[0]
        closed_ct = conn.execute(
            "SELECT COUNT(*) FROM kyc_queries WHERE status IN ('Resolved','Closed')"
        ).fetchone()[0]
        breaches = conn.execute("SELECT COUNT(*) FROM kyc_queries WHERE sla_breached = 1").fetchone()[0]
        by_priority = conn.execute(
            "SELECT priority, COUNT(*) AS n FROM kyc_queries GROUP BY priority ORDER BY priority"
        ).fetchall()
        by_category = conn.execute(
            "SELECT category, COUNT(*) AS n FROM kyc_queries GROUP BY category ORDER BY n DESC"
        ).fetchall()
    return {
        "total": total,
        "open": open_ct,
        "closed": closed_ct,
        "breaches": breaches,
        "by_priority": [dict(r) for r in by_priority],
        "by_category": [dict(r) for r in by_category],
    }
