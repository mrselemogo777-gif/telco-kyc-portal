"""SLA tracking + escalation management."""
from datetime import datetime

from database import get_connection, with_transaction
from config import ESCALATION_TIERS


def list_sla_events(ticket_type=None, priority=None):
    sql = "SELECT * FROM sla_events WHERE 1=1"
    params = []
    if ticket_type:
        sql += " AND ticket_type = ?"
        params.append(ticket_type)
    if priority:
        sql += " AND priority = ?"
        params.append(priority)
    sql += " ORDER BY created_at DESC"
    with get_connection() as conn:
        return conn.execute(sql, params).fetchall()


def sla_status_for_event(event):
    """Compute On Track / At Risk / Breached for one SLA event."""
    if event["resolved_at"]:
        return "Met"
    now = datetime.utcnow()
    due = datetime.fromisoformat(event["resolution_due"])
    delta_hours = (due - now).total_seconds() / 3600
    if delta_hours < 0:
        return "Breached"
    if delta_hours < 2:
        return "At Risk"
    return "On Track"


def dashboard_stats():
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM sla_events").fetchone()[0]
        breached = conn.execute(
            "SELECT COUNT(*) FROM sla_events WHERE breached = 1 OR (resolved_at IS NULL AND resolution_due < ?)",
            (datetime.utcnow().isoformat(timespec="seconds"),),
        ).fetchone()[0]
        met = conn.execute(
            "SELECT COUNT(*) FROM sla_events WHERE resolved_at IS NOT NULL AND resolved_at <= resolution_due"
        ).fetchone()[0]
        by_priority = conn.execute(
            "SELECT priority, COUNT(*) AS n FROM sla_events GROUP BY priority ORDER BY priority"
        ).fetchall()
    return {
        "total": total,
        "breached": breached,
        "met": met,
        "compliance_pct": round(((total - breached) / total * 100), 1) if total else 100.0,
        "by_priority": [dict(r) for r in by_priority],
    }


def list_escalations(resolved=None):
    sql = "SELECT * FROM escalations WHERE 1=1"
    params = []
    if resolved is not None:
        sql += " AND resolved = ?"
        params.append(1 if resolved else 0)
    sql += " ORDER BY created_at DESC"
    with get_connection() as conn:
        return conn.execute(sql, params).fetchall()


def escalate_ticket(ticket_ref, current_role, reason, tier=None):
    if not ticket_ref or not current_role or not reason:
        return False, "Ticket ref, current role and reason are required."
    next_tier = tier
    if next_tier is None:
        last = _last_tier(ticket_ref)
        next_tier = (last or 0) + 1
    if next_tier not in ESCALATION_TIERS:
        return False, f"Tier {next_tier} not defined in escalation matrix."
    tier_info = ESCALATION_TIERS[next_tier]
    try:
        with with_transaction() as cur:
            cur.execute(
                """INSERT INTO escalations
                   (ticket_ref, tier, from_role, to_role, reason, created_at)
                   VALUES (?,?,?,?,?,?)""",
                (ticket_ref, next_tier, current_role, tier_info["to_role"], reason,
                 datetime.utcnow().isoformat(timespec="seconds")),
            )
        return True, f"Ticket {ticket_ref} escalated to Tier {next_tier} ({tier_info['to_role']})."
    except Exception as exc:
        return False, f"Error: {exc}"


def _last_tier(ticket_ref):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT MAX(tier) FROM escalations WHERE ticket_ref = ?", (ticket_ref,)
        ).fetchone()
    return row[0] if row and row[0] is not None else None


def resolve_escalation(ticket_ref):
    try:
        with with_transaction() as cur:
            cur.execute(
                "UPDATE escalations SET resolved = 1, resolved_at = ? WHERE ticket_ref = ? AND resolved = 0",
                (datetime.utcnow().isoformat(timespec="seconds"), ticket_ref),
            )
        return True, f"Escalation(s) for {ticket_ref} marked resolved."
    except Exception as exc:
        return False, f"Error: {exc}"
