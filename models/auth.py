"""Authentication & role-based access control (demo)."""
import hashlib
import secrets

from database import get_connection


DEMO_USERS = {
    "intern":  {"password": "intern123",  "role": "Intern",                   "name": "Thabo Molefe"},
    "officer": {"password": "officer123", "role": "Business Support Officer", "name": "Kagiso Ndlovu"},
    "lead":    {"password": "lead123",    "role": "Team Lead",                "name": "Naledi Moyo"},
    "manager": {"password": "manager123", "role": "Manager",                  "name": "Sipho Dube"},
}


def _hash(password: str, salt: str | None = None) -> str:
    if salt is None:
        salt = secrets.token_hex(16)
    digest = hashlib.sha256((salt + password).encode()).hexdigest()
    return f"{salt}${digest}"


def _verify_hash(password: str, stored: str) -> bool:
    try:
        salt, _ = stored.split("$", 1)
    except ValueError:
        return False
    return _hash(password, salt) == stored


def ensure_users():
    with get_connection() as conn:
        if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]:
            return
        for username, info in DEMO_USERS.items():
            conn.execute(
                "INSERT INTO users(username, full_name, role, email, password_hash) "
                "VALUES (?,?,?,?,?)",
                (username, info["name"], info["role"], f"{username}@mascom.bw", _hash(info["password"])),
            )
        conn.commit()


def verify(username: str, password: str):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE username = ? AND is_active = 1", (username,)
        ).fetchone()
    if not row:
        return None
    stored = row["password_hash"]
    if stored and _verify_hash(password, stored):
        return {"username": row["username"], "role": row["role"], "name": row["full_name"]}
    return None


def has_role(user: dict, *roles: str) -> bool:
    return bool(user) and user.get("role") in roles
