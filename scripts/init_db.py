#!/usr/bin/env python3
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.auth import hash_password
from app.db import get_conn, init_db


def ensure_user(conn, username, password, role):
    row = conn.execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone()
    now = datetime.now(timezone.utc).isoformat()

    if row:
        conn.execute(
            "UPDATE users SET role = ?, is_active = 1 WHERE id = ?",
            (role, row["id"]),
        )
        print(f"[init_db] updated {username} role={role}")
    else:
        conn.execute(
            """
            INSERT INTO users (username, password_hash, role, is_active, created_at)
            VALUES (?, ?, ?, 1, ?)
            """,
            (username, hash_password(password), role, now),
        )
        print(f"[init_db] created {username} role={role}")


def main():
    init_db()
    conn = get_conn()

    ensure_user(conn, "admin", "AdminPass123!", "admin")
    ensure_user(conn, "analyst", "AnalystPass123!", "user")

    conn.commit()

    for row in conn.execute("SELECT id, username, role, is_active FROM users ORDER BY id"):
        print(dict(row))

    conn.close()


if __name__ == "__main__":
    main()