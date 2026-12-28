"""
NearNow Authentication, Session & Security Module

Design highlights (zero external dependencies beyond Python stdlib + FastAPI):
- Password hashing: memory-hard scrypt (n=16384, r=8, p=1, dklen=32) with per-user
  16-byte CSPRNG salt and constant-time comparison (hmac.compare_digest).
- Timing-attack mitigation: dummy scrypt verification when email does not exist.
- Sessions: 256-bit opaque CSPRNG tokens (secrets.token_urlsafe(32)). Only SHA-256
  token hashes are stored in SQLite, so a DB leak cannot hijack live sessions.
- Transport: HttpOnly, SameSite=Lax, Secure (on HTTPS / NEARNOW_COOKIE_SECURE=1)
  cookies for browsers (immune to XSS theft), plus Authorization: Bearer support.
- CSRF protection: per-session random CSRF token mirrored in cookie `nearnow_csrf`
  and enforced via `X-CSRF-Token` header on unsafe cookie-authenticated requests.
- Brute-force defense: IP sliding-window rate limiter + per-account lockout
  (5 consecutive failures → 15-minute lock).
- RBAC: `user` (default) and `admin` (only promoted via NEARNOW_ADMIN_EMAILS env
  or CLI, never through self-registration).
- Privacy-preserving audit trail in `auth_audit_log`.
"""

import base64
import hashlib
import hmac
import os
import re
import secrets
import threading
import time
import uuid
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
from typing import Dict, Optional, Tuple

from fastapi import Depends, HTTPException, Request, Response, status

from .database import get_db

# =====================================================================
# CONFIGURATION
# =====================================================================

SESSION_COOKIE_NAME = "nearnow_session"
CSRF_COOKIE_NAME = "nearnow_csrf"
CSRF_HEADER_NAME = "X-CSRF-Token"

SCRYPT_N = 16384
SCRYPT_R = 8
SCRYPT_P = 1
SCRYPT_DKLEN = 32
SALT_BYTES = 16

SESSION_TTL_HOURS = int(os.environ.get("NEARNOW_SESSION_TTL_HOURS", "168"))  # 7 days
MAX_FAILED_ATTEMPTS = int(os.environ.get("NEARNOW_MAX_FAILED_ATTEMPTS", "5"))
LOCKOUT_MINUTES = int(os.environ.get("NEARNOW_LOCKOUT_MINUTES", "15"))

ADMIN_EMAILS = {
    e.strip().lower()
    for e in os.environ.get("NEARNOW_ADMIN_EMAILS", "").split(",")
    if e.strip()
}

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")
SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}

# Pre-computed dummy scrypt hash used when looking up a non-existent account
_DUMMY_PASSWORD_HASH: Optional[str] = None


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _iso_utc(dt: datetime) -> str:
    return dt.replace(microsecond=0).isoformat()


def _parse_iso(ts: Optional[str]) -> Optional[datetime]:
    if not ts:
        return None
    try:
        dt = datetime.fromisoformat(ts)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except Exception:
        return None


def _sha256_hex(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _email_audit_hash(email: str) -> str:
    return _sha256_hex(email.strip().lower())[:16]


def get_client_ip(request: Request) -> str:
    # Only trust proxy header if explicitly configured
    if os.environ.get("NEARNOW_TRUST_PROXY", "0") == "1":
        fwd = request.headers.get("X-Forwarded-For", "")
        if fwd:
            return fwd.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def _is_secure_cookie(request: Request) -> bool:
    if os.environ.get("NEARNOW_COOKIE_SECURE", "").lower() in ("1", "true", "yes"):
        return True
    if request.headers.get("X-Forwarded-Proto", "").lower() == "https":
        return True
    return request.url.scheme == "https"


# =====================================================================
# PASSWORD HASHING & POLICY VALIDATION
# =====================================================================

def hash_password(password: str) -> str:
    """Hash a password with scrypt + random 16-byte salt (versioned format)."""
    salt = secrets.token_bytes(SALT_BYTES)
    dk = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P,
        dklen=SCRYPT_DKLEN,
    )
    salt_b64 = base64.b64encode(salt).decode("ascii")
    dk_b64 = base64.b64encode(dk).decode("ascii")
    return f"scrypt${SCRYPT_N}${SCRYPT_R}${SCRYPT_P}${salt_b64}${dk_b64}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Constant-time verification of a password against its stored scrypt hash."""
    try:
        parts = stored_hash.split("$")
        if len(parts) != 6 or parts[0] != "scrypt":
            return False
        n, r, p = int(parts[1]), int(parts[2]), int(parts[3])
        salt = base64.b64decode(parts[4])
        expected = base64.b64decode(parts[5])
        actual = hashlib.scrypt(
            password.encode("utf-8"),
            salt=salt,
            n=n,
            r=r,
            p=p,
            dklen=len(expected),
        )
        return hmac.compare_digest(actual, expected)
    except Exception:
        return False


def dummy_verify(password: str) -> None:
    """Spend equal scrypt time when an email is not found to blunt timing probes."""
    global _DUMMY_PASSWORD_HASH
    if _DUMMY_PASSWORD_HASH is None:
        _DUMMY_PASSWORD_HASH = hash_password(secrets.token_urlsafe(24))
    verify_password(password, _DUMMY_PASSWORD_HASH)


def normalize_email(email: str) -> str:
    cleaned = (email or "").strip().lower()
    if not EMAIL_REGEX.match(cleaned) or len(cleaned) > 254:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Please enter a valid email address.",
        )
    return cleaned


def validate_password_strength(password: str, email: str = "", display_name: str = "") -> None:
    """Enforce OWASP-aligned strong password policy."""
    errors = []
    if len(password) < 10:
        errors.append("at least 10 characters")
    if len(password) > 128:
        errors.append("at most 128 characters")
    if not re.search(r"[A-Z]", password):
        errors.append("an uppercase letter (A-Z)")
    if not re.search(r"[a-z]", password):
        errors.append("a lowercase letter (a-z)")
    if not re.search(r"\d", password):
        errors.append("a number (0-9)")
    if not re.search(r"[^A-Za-z0-9\s]", password):
        errors.append("a special character (e.g. !@#$%^&*)")

    lower_pw = password.lower()
    if email:
        local = email.split("@")[0].lower()
        if len(local) >= 4 and local in lower_pw:
            errors.append("cannot contain your email name")
    if display_name and len(display_name.strip()) >= 4 and display_name.strip().lower() in lower_pw:
        errors.append("cannot contain your display name")

    common = {"password123!", "qwerty1234!", "admin12345!", "welcome123!", "nearnow123!"}
    if lower_pw in common:
        errors.append("cannot be a commonly used password")

    if errors:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Password must include: " + ", ".join(errors) + ".",
        )


# =====================================================================
# IN-MEMORY SLIDING-WINDOW RATE LIMITER
# =====================================================================

class RateLimiter:
    """Thread-safe sliding-window rate limiter keyed by (bucket, client_ip)."""

    def __init__(self):
        self._lock = threading.Lock()
        self._hits: Dict[Tuple[str, str], deque] = defaultdict(deque)

    def check(self, bucket: str, client_ip: str, limit: int, window_seconds: int) -> None:
        now = time.monotonic()
        cutoff = now - window_seconds
        key = (bucket, client_ip)
        with self._lock:
            q = self._hits[key]
            while q and q[0] <= cutoff:
                q.popleft()
            if len(q) >= limit:
                retry_after = max(1, int(q[0] + window_seconds - now))
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Too many requests. Please wait {retry_after} seconds and try again.",
                    headers={"Retry-After": str(retry_after)},
                )
            q.append(now)

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


rate_limiter = RateLimiter()


# =====================================================================
# AUDIT LOGGING
# =====================================================================

def log_audit_event(
    event_type: str,
    request: Optional[Request] = None,
    user_id: Optional[str] = None,
    email: Optional[str] = None,
    detail: str = "",
) -> None:
    try:
        conn = get_db()
        conn.execute(
            """
            INSERT INTO auth_audit_log (event_type, user_id, email_hash, ip_address, user_agent, detail, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                event_type,
                user_id,
                _email_audit_hash(email) if email else None,
                get_client_ip(request) if request else None,
                (request.headers.get("User-Agent", "")[:240] if request else None),
                detail[:200],
                _iso_utc(_utc_now()),
            ),
        )
        conn.commit()
        conn.close()
    except Exception:
        # Audit failure must never crash auth path
        pass


# =====================================================================
# SESSION MANAGEMENT & COOKIES
# =====================================================================

def create_session(user_id: str, request: Request) -> Tuple[str, str, str, str]:
    """Create a server-side session; returns (session_id, raw_token, csrf_token, expires_at)."""
    now = _utc_now()
    expires = now + timedelta(hours=SESSION_TTL_HOURS)
    session_id = f"ses_{uuid.uuid4().hex[:16]}"
    raw_token = secrets.token_urlsafe(32)
    token_hash = _sha256_hex(raw_token)
    csrf_token = secrets.token_urlsafe(24)

    conn = get_db()
    # Clean expired sessions for this user opportunistically
    conn.execute(
        "DELETE FROM sessions WHERE user_id = ? AND (expires_at < ? OR revoked_at IS NOT NULL)",
        (user_id, _iso_utc(now)),
    )
    conn.execute(
        """
        INSERT INTO sessions (id, user_id, token_hash, csrf_token, ip_address, user_agent, created_at, last_seen_at, expires_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            session_id,
            user_id,
            token_hash,
            csrf_token,
            get_client_ip(request),
            request.headers.get("User-Agent", "")[:240],
            _iso_utc(now),
            _iso_utc(now),
            _iso_utc(expires),
        ),
    )
    conn.commit()
    conn.close()
    return session_id, raw_token, csrf_token, _iso_utc(expires)


def set_auth_cookies(response: Response, request: Request, raw_token: str, csrf_token: str) -> None:
    max_age = SESSION_TTL_HOURS * 3600
    secure = _is_secure_cookie(request)
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=raw_token,
        httponly=True,
        secure=secure,
        samesite="lax",
        max_age=max_age,
        path="/",
    )
    # Readable by JS so SPA can echo it in X-CSRF-Token header
    response.set_cookie(
        key=CSRF_COOKIE_NAME,
        value=csrf_token,
        httponly=False,
        secure=secure,
        samesite="lax",
        max_age=max_age,
        path="/",
    )


def clear_auth_cookies(response: Response, request: Request) -> None:
    secure = _is_secure_cookie(request)
    response.delete_cookie(key=SESSION_COOKIE_NAME, path="/", samesite="lax", secure=secure, httponly=True)
    response.delete_cookie(key=CSRF_COOKIE_NAME, path="/", samesite="lax", secure=secure, httponly=False)


def revoke_session_by_token(raw_token: str) -> bool:
    conn = get_db()
    cur = conn.execute(
        "UPDATE sessions SET revoked_at = ? WHERE token_hash = ? AND revoked_at IS NULL",
        (_iso_utc(_utc_now()), _sha256_hex(raw_token)),
    )
    changed = cur.rowcount > 0
    conn.commit()
    conn.close()
    return changed


def revoke_all_user_sessions(user_id: str, except_session_id: Optional[str] = None) -> int:
    conn = get_db()
    if except_session_id:
        cur = conn.execute(
            "UPDATE sessions SET revoked_at = ? WHERE user_id = ? AND id != ? AND revoked_at IS NULL",
            (_iso_utc(_utc_now()), user_id, except_session_id),
        )
    else:
        cur = conn.execute(
            "UPDATE sessions SET revoked_at = ? WHERE user_id = ? AND revoked_at IS NULL",
            (_iso_utc(_utc_now()), user_id),
        )
    count = cur.rowcount
    conn.commit()
    conn.close()
    return count


def _extract_token(request: Request) -> Tuple[Optional[str], str]:
    """Return (raw_token, source) where source is 'bearer', 'cookie', or 'none'."""
    auth_header = request.headers.get("Authorization", "")
    if auth_header.lower().startswith("bearer "):
        tok = auth_header[7:].strip()
        if tok:
            return tok, "bearer"
    cookie_tok = request.cookies.get(SESSION_COOKIE_NAME)
    if cookie_tok:
        return cookie_tok, "cookie"
    return None, "none"


def _resolve_session(request: Request, enforce_csrf: bool = False) -> Optional[dict]:
    raw_token, source = _extract_token(request)
    if not raw_token:
        return None

    token_hash = _sha256_hex(raw_token)
    now = _utc_now()
    conn = get_db()
    row = conn.execute(
        """
        SELECT s.id AS session_id, s.csrf_token, s.expires_at, s.revoked_at, s.last_seen_at,
               u.id, u.email, u.display_name, u.role, u.is_active, u.is_verified, u.created_at, u.last_login_at
        FROM sessions s
        JOIN users u ON u.id = s.user_id
        WHERE s.token_hash = ?
        """,
        (token_hash,),
    ).fetchone()

    if not row or row["revoked_at"] is not None or not row["is_active"]:
        conn.close()
        return None

    expires_at = _parse_iso(row["expires_at"])
    if not expires_at or expires_at <= now:
        conn.execute("UPDATE sessions SET revoked_at = ? WHERE id = ?", (_iso_utc(now), row["session_id"]))
        conn.commit()
        conn.close()
        return None

    # Update last_seen_at at most every 60 seconds to avoid unnecessary writes
    last_seen = _parse_iso(row["last_seen_at"])
    if not last_seen or (now - last_seen).total_seconds() > 60:
        conn.execute("UPDATE sessions SET last_seen_at = ? WHERE id = ?", (_iso_utc(now), row["session_id"]))
        conn.commit()
    conn.close()

    # Enforce CSRF token on cookie-authenticated state-changing requests
    if enforce_csrf and source == "cookie" and request.method.upper() not in SAFE_METHODS:
        supplied = request.headers.get(CSRF_HEADER_NAME, "")
        if not supplied or not hmac.compare_digest(supplied, row["csrf_token"]):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="CSRF token missing or invalid. Please refresh the page and try again.",
            )

    return {
        "id": row["id"],
        "email": row["email"],
        "display_name": row["display_name"],
        "role": row["role"],
        "is_verified": bool(row["is_verified"]),
        "created_at": row["created_at"],
        "last_login_at": row["last_login_at"],
        "session_id": row["session_id"],
        "csrf_token": row["csrf_token"],
        "auth_source": source,
        "raw_token": raw_token,
    }


def get_current_user_optional(request: Request) -> Optional[dict]:
    """Return authenticated user dict if valid session present, else None."""
    try:
        return _resolve_session(request, enforce_csrf=False)
    except HTTPException:
        return None


def get_current_user(request: Request) -> dict:
    """Require a valid authenticated session (and CSRF header for cookie mutations)."""
    user = _resolve_session(request, enforce_csrf=True)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please sign in to continue.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def require_admin(user: dict = Depends(get_current_user)) -> dict:
    """Require an authenticated admin account."""
    if user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator privileges are required for this action.",
        )
    return user


def verify_same_origin(request: Request) -> None:
    """Light Origin check on login/register to block cross-site login CSRF."""
    origin = request.headers.get("Origin")
    if not origin:
        return
    allowed_env = os.environ.get("NEARNOW_CORS_ORIGINS", "")
    allowed = {o.strip().rstrip("/") for o in allowed_env.split(",") if o.strip()}
    host_origin = f"{request.url.scheme}://{request.url.netloc}".rstrip("/")
    allowed.add(host_origin)
    # Honor TLS-terminating reverse proxy headers (e.g., Render / Railway)
    fwd_proto = request.headers.get("X-Forwarded-Proto", "").split(",")[0].strip().lower()
    fwd_host = request.headers.get("X-Forwarded-Host", "").split(",")[0].strip()
    if fwd_proto in ("http", "https"):
        allowed.add(f"{fwd_proto}://{request.url.netloc}".rstrip("/"))
        if fwd_host:
            allowed.add(f"{fwd_proto}://{fwd_host}".rstrip("/"))
    elif fwd_host:
        allowed.add(f"{request.url.scheme}://{fwd_host}".rstrip("/"))
    # Allow localhost variants during local dev
    if request.url.hostname in ("127.0.0.1", "localhost"):
        port = request.url.port
        if port:
            allowed.add(f"http://127.0.0.1:{port}")
            allowed.add(f"http://localhost:{port}")
    if origin.rstrip("/") not in allowed:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cross-origin authentication request rejected.",
        )


def is_admin_email(email: str) -> bool:
    return email.strip().lower() in ADMIN_EMAILS


def public_user(user: dict) -> dict:
    return {
        "id": user["id"],
        "email": user["email"],
        "display_name": user["display_name"],
        "role": user["role"],
        "is_verified": bool(user.get("is_verified", False)),
        "created_at": user["created_at"],
        "last_login_at": user.get("last_login_at"),
    }
