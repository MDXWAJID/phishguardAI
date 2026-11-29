import secrets
from datetime import datetime, timedelta, timezone

import bcrypt

from .config import SESSION_TTL_HOURS
from .db import get_conn


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(rounds=12)).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except Exception:
        return False


def session_max_age() -> int:
    return int(SESSION_TTL_HOURS * 3600)


def create_session(user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    now = datetime.now(timezone.utc)
    expires = now + timedelta(hours=SESSION_TTL_HOURS)

    conn = get_conn()
    conn.execute(
        """
        INSERT INTO sessions (token, user_id, created_at, expires_at)
        VALUES (?, ?, ?, ?)
        """,
        (token, user_id, now.isoformat(), expires.isoformat()),
    )
    conn.commit()
    conn.close()
    return token


def delete_session(token: str) -> None:
    conn = get_conn()
    conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
    conn.commit()
    conn.close()


def get_current_user(request):
    token = request.cookies.get("session_token")
    if not token:
        return None

    now = datetime.now(timezone.utc).isoformat()
    conn = get_conn()
    row = conn.execute(
        """
        SELECT
            users.id,
            users.username,
            users.role,
            users.is_active
        FROM sessions
        JOIN users ON users.id = sessions.user_id
        WHERE sessions.token = ?
          AND sessions.expires_at > ?
          AND users.is_active = 1
        """,
        (token, now),
    ).fetchone()
    conn.close()

    if row is None:
        return None
    return dict(row)