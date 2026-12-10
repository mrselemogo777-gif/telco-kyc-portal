"""Shared helpers — money formatting, ref numbers, validators."""
from datetime import datetime, timedelta
import re

from config import CURRENCY_CODE, CURRENCY_SYMBOL, SLA_MATRIX
from database import get_connection


def money(amount, decimals=2):
    try:
        return f"{CURRENCY_SYMBOL} {float(amount):,.{decimals}f}"
    except (TypeError, ValueError):
        return f"{CURRENCY_SYMBOL} 0.00"


def money0(amount):
    return money(amount, decimals=0)


def _next_ref(cur, table: str, prefix: str) -> str:
    row = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()
    return f"{prefix}-{datetime.now().strftime('%Y%m')}-{row[0] + 1:04d}"


def next_kyc_ref(cur):
    return _next_ref(cur, "kyc_queries", "KYC")


def next_qa_ref(cur):
    return _next_ref(cur, "qa_tests", "QA")


def next_recon_ref(cur):
    return _next_ref(cur, "reconciliations", "RECON")


def next_task_ref(cur):
    return _next_ref(cur, "software_dev_tasks", "DEV")


def is_valid_bw_msisdn(value: str) -> bool:
    """Botswana MSISDN: +267 7X XXX XXX (or local 7X XXX XXX)."""
    if not value:
        return False
    digits = re.sub(r"\D", "", value)
    if digits.startswith("267"):
        digits = digits[3:]
    return len(digits) == 8 and digits[0] == "7"


def is_valid_omang(value: str) -> bool:
    """Botswana Omang: 9 digits."""
    if not value:
        return False
    return bool(re.fullmatch(r"\d{9}", re.sub(r"\D", "", value)))


def sla_due(priority: str, opened_at: datetime) -> dict:
    matrix = SLA_MATRIX.get(priority, SLA_MATRIX["P3-Medium"])
    return {
        "response_due": (opened_at + timedelta(hours=matrix["response_hours"])).isoformat(timespec="seconds"),
        "resolution_due": (opened_at + timedelta(hours=matrix["resolution_hours"])).isoformat(timespec="seconds"),
    }


def sla_status(resolution_due_iso: str, resolved_at_iso: str | None = None) -> str:
    due = datetime.fromisoformat(resolution_due_iso)
    now = datetime.fromisoformat(resolved_at_iso) if resolved_at_iso else datetime.utcnow()
    delta_hours = (due - now).total_seconds() / 3600
    if delta_hours < 0:
        return "Breached"
    if delta_hours < 2:
        return "At Risk"
    return "On Track"
