"""Customer Experience — NPS, CSAT, Voice of Customer."""
from database import get_connection, with_transaction


def list_feedback(channel=None, category=None):
    sql = "SELECT * FROM feedback WHERE 1=1"
    params = []
    if channel:
        sql += " AND channel = ?"
        params.append(channel)
    if category:
        sql += " AND category = ?"
        params.append(category)
    sql += " ORDER BY created_at DESC"
    with get_connection() as conn:
        return conn.execute(sql, params).fetchall()


def add_feedback(customer_msisdn, channel, category, nps_score, csat_score, verbatim=""):
    try:
        with with_transaction() as cur:
            cur.execute(
                """INSERT INTO feedback
                   (customer_msisdn, channel, category, nps_score, csat_score, verbatim)
                   VALUES (?,?,?,?,?,?)""",
                (customer_msisdn, channel, category, nps_score, csat_score, verbatim),
            )
        return True, "Feedback recorded."
    except Exception as exc:
        return False, f"Error: {exc}"


def nps_breakdown():
    """NPS = % Promoters (9-10) − % Detractors (0-6). Passives (7-8) ignored."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT nps_score, COUNT(*) AS n FROM feedback WHERE nps_score IS NOT NULL GROUP BY nps_score"
        ).fetchall()
    promoters = sum(r["n"] for r in rows if r["nps_score"] >= 9)
    passives = sum(r["n"] for r in rows if 7 <= r["nps_score"] <= 8)
    detractors = sum(r["n"] for r in rows if r["nps_score"] <= 6)
    total = promoters + passives + detractors
    nps = round(((promoters - detractors) / total * 100), 1) if total else 0.0
    return {
        "promoters": promoters,
        "passives": passives,
        "detractors": detractors,
        "total": total,
        "nps": nps,
    }


def csat_breakdown():
    """CSAT = % of responses rated 4 or 5 out of 5."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT csat_score, COUNT(*) AS n FROM feedback WHERE csat_score IS NOT NULL GROUP BY csat_score"
        ).fetchall()
    counts = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
    for r in rows:
        if r["csat_score"] in counts:
            counts[r["csat_score"]] = r["n"]
    total = sum(counts.values())
    satisfied = counts[4] + counts[5]
    csat = round((satisfied / total * 100), 1) if total else 0.0
    return {"counts": counts, "total": total, "csat_pct": csat, "satisfied": satisfied}


def top_categories(limit=5):
    with get_connection() as conn:
        rows = conn.execute(
            """SELECT category, COUNT(*) AS n, AVG(csat_score) AS avg_csat
               FROM feedback WHERE category IS NOT NULL
               GROUP BY category ORDER BY n DESC LIMIT ?""",
            (limit,),
        ).fetchall()
    return [dict(r) for r in rows]


def recent_verbatims(limit=10):
    with get_connection() as conn:
        rows = conn.execute(
            """SELECT customer_msisdn, channel, category, nps_score, csat_score, verbatim, created_at
               FROM feedback WHERE verbatim IS NOT NULL AND verbatim != ''
               ORDER BY created_at DESC LIMIT ?""",
            (limit,),
        ).fetchall()
    return [dict(r) for r in rows]


def dashboard_stats():
    nps = nps_breakdown()
    csat = csat_breakdown()
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM feedback").fetchone()[0]
    return {
        "total_feedback": total,
        "nps": nps,
        "csat": csat,
        "top_categories": top_categories(),
    }
