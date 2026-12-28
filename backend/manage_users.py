"""
CLI utility to safely manage NearNow user roles (promote/demote admin, list users).
Admin privileges can NEVER be self-assigned through the public HTTP API.

Usage:
    python -m backend.manage_users list
    python -m backend.manage_users promote user@example.com
    python -m backend.manage_users demote user@example.com
    python -m backend.manage_users unlock user@example.com
"""
import sys
from .database import get_db, init_db


def main():
    init_db()
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    cmd = sys.argv[1].lower()
    conn = get_db()

    if cmd == "list":
        rows = conn.execute(
            "SELECT id, email, display_name, role, is_active, failed_attempts, locked_until FROM users ORDER BY created_at DESC"
        ).fetchall()
        if not rows:
            print("No users registered yet.")
        for r in rows:
            print(f"{r['id']} | {r['email']} | {r['display_name']} | role={r['role']} | active={r['is_active']} | fails={r['failed_attempts']} | lock={r['locked_until']}")
    elif cmd in ("promote", "demote", "unlock") and len(sys.argv) == 3:
        email = sys.argv[2].strip().lower()
        if cmd == "promote":
            cur = conn.execute("UPDATE users SET role = 'admin' WHERE email = ?", (email,))
        elif cmd == "demote":
            cur = conn.execute("UPDATE users SET role = 'user' WHERE email = ?", (email,))
        else:
            cur = conn.execute("UPDATE users SET failed_attempts = 0, locked_until = NULL WHERE email = ?", (email,))
        conn.commit()
        if cur.rowcount == 0:
            print(f"User not found: {email}")
            sys.exit(1)
        print(f"Success: {cmd} applied to {email}")
    else:
        print(__doc__)
        sys.exit(1)

    conn.close()


if __name__ == "__main__":
    main()
