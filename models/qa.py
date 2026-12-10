"""QA testing business logic — CRUD + pass-rate analytics."""
from datetime import datetime

from database import get_connection, with_transaction
from models.base import next_qa_ref


def list_qa_tests(platform=None, result=None, test_type=None):
    sql = "SELECT * FROM qa_tests WHERE 1=1"
    params = []
    if platform:
        sql += " AND platform = ?"
        params.append(platform)
    if result:
        sql += " AND result = ?"
        params.append(result)
    if test_type:
        sql += " AND test_type = ?"
        params.append(test_type)
    sql += " ORDER BY executed_at DESC"
    with get_connection() as conn:
        return conn.execute(sql, params).fetchall()


def add_qa_test(platform, test_name, test_type, result, severity, tester, notes=""):
    if not platform or not test_name or not result:
        return False, "Platform, test name and result are required."
    try:
        with with_transaction() as cur:
            ref = next_qa_ref(cur)
            cur.execute(
                """INSERT INTO qa_tests
                   (test_ref, platform, test_name, test_type, result, severity, tester, executed_at, notes)
                   VALUES (?,?,?,?,?,?,?,?,?)""",
                (ref, platform, test_name, test_type, result, severity, tester,
                 datetime.utcnow().isoformat(timespec="seconds"), notes),
            )
        return True, f"QA test {ref} logged."
    except Exception as exc:
        return False, f"Error: {exc}"


def dashboard_stats():
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM qa_tests").fetchone()[0]
        passed = conn.execute("SELECT COUNT(*) FROM qa_tests WHERE result = 'Pass'").fetchone()[0]
        failed = conn.execute("SELECT COUNT(*) FROM qa_tests WHERE result = 'Fail'").fetchone()[0]
        critical_fails = conn.execute(
            "SELECT COUNT(*) FROM qa_tests WHERE result = 'Fail' AND severity = 'Critical'"
        ).fetchone()[0]
        by_platform = conn.execute(
            "SELECT platform, result, COUNT(*) AS n FROM qa_tests GROUP BY platform, result"
        ).fetchall()
    pass_rate = (passed / total * 100) if total else 0
    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "critical_fails": critical_fails,
        "pass_rate": round(pass_rate, 1),
        "by_platform": [dict(r) for r in by_platform],
    }
