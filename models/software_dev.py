"""Software development — Kanban board, PRs, deploys, bug fixes."""
from datetime import datetime

from database import get_connection, with_transaction
from models.base import next_task_ref


def list_tasks(board_status=None):
    sql = "SELECT * FROM software_dev_tasks WHERE 1=1"
    params = []
    if board_status:
        sql += " AND board_status = ?"
        params.append(board_status)
    sql += " ORDER BY updated_at DESC"
    with get_connection() as conn:
        return conn.execute(sql, params).fetchall()


def add_task(title, description, priority, assigned_to, board_status="To Do"):
    if not title:
        return False, "Title is required."
    try:
        with with_transaction() as cur:
            ref = next_task_ref(cur)
            cur.execute(
                """INSERT INTO software_dev_tasks
                   (task_ref, title, description, board_status, priority, assigned_to,
                    created_at, updated_at)
                   VALUES (?,?,?,?,?,?,?,?)""",
                (ref, title, description, board_status, priority, assigned_to,
                 datetime.utcnow().isoformat(timespec="seconds"),
                 datetime.utcnow().isoformat(timespec="seconds")),
            )
        return True, f"Task {ref} created."
    except Exception as exc:
        return False, f"Error: {exc}"


def move_task(task_ref, new_status):
    valid = ["To Do", "In Progress", "In Review", "Done"]
    if new_status not in valid:
        return False, f"Invalid status: {new_status}"
    try:
        with with_transaction() as cur:
            cur.execute(
                "UPDATE software_dev_tasks SET board_status = ?, updated_at = ? WHERE task_ref = ?",
                (new_status, datetime.utcnow().isoformat(timespec="seconds"), task_ref),
            )
        return True, f"Task {task_ref} → {new_status}."
    except Exception as exc:
        return False, f"Error: {exc}"


def link_pr(task_ref, pr_ref):
    try:
        with with_transaction() as cur:
            cur.execute(
                "UPDATE software_dev_tasks SET pr_ref = ?, updated_at = ? WHERE task_ref = ?",
                (pr_ref, datetime.utcnow().isoformat(timespec="seconds"), task_ref),
            )
        return True, f"PR {pr_ref} linked to {task_ref}."
    except Exception as exc:
        return False, f"Error: {exc}"


def record_deploy(task_ref, environment):
    valid = ["Dev", "Staging", "Production"]
    if environment not in valid:
        return False, f"Invalid environment: {environment}"
    try:
        with with_transaction() as cur:
            cur.execute(
                "UPDATE software_dev_tasks SET deploy_env = ?, updated_at = ? WHERE task_ref = ?",
                (environment, datetime.utcnow().isoformat(timespec="seconds"), task_ref),
            )
        return True, f"Deploy recorded: {task_ref} → {environment}."
    except Exception as exc:
        return False, f"Error: {exc}"


def record_bug_fix(task_ref, bug_ref):
    try:
        with with_transaction() as cur:
            cur.execute(
                "UPDATE software_dev_tasks SET bug_ref = ?, updated_at = ? WHERE task_ref = ?",
                (bug_ref, datetime.utcnow().isoformat(timespec="seconds"), task_ref),
            )
        return True, f"Bug {bug_ref} fixed in {task_ref}."
    except Exception as exc:
        return False, f"Error: {exc}"


def kanban_summary():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT board_status, COUNT(*) AS n FROM software_dev_tasks GROUP BY board_status"
        ).fetchall()
    board = {"To Do": 0, "In Progress": 0, "In Review": 0, "Done": 0}
    for r in rows:
        board[r["board_status"]] = r["n"]
    return board


def dashboard_stats():
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM software_dev_tasks").fetchone()[0]
        with_pr = conn.execute(
            "SELECT COUNT(*) FROM software_dev_tasks WHERE pr_ref IS NOT NULL"
        ).fetchone()[0]
        in_prod = conn.execute(
            "SELECT COUNT(*) FROM software_dev_tasks WHERE deploy_env = 'Production'"
        ).fetchone()[0]
        bug_fixes = conn.execute(
            "SELECT COUNT(*) FROM software_dev_tasks WHERE bug_ref IS NOT NULL"
        ).fetchone()[0]
    return {
        "total": total,
        "with_pr": with_pr,
        "in_prod": in_prod,
        "bug_fixes": bug_fixes,
        "kanban": kanban_summary(),
    }
