import os
import sqlite3
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from .auth import (
    LOCKOUT_MINUTES,
    MAX_FAILED_ATTEMPTS,
    clear_auth_cookies,
    create_session,
    dummy_verify,
    get_client_ip,
    get_current_user,
    get_current_user_optional,
    hash_password,
    is_admin_email,
    log_audit_event,
    normalize_email,
    public_user,
    rate_limiter,
    require_admin,
    revoke_all_user_sessions,
    revoke_session_by_token,
    set_auth_cookies,
    validate_password_strength,
    verify_password,
    verify_same_origin,
)
from .database import get_db, haversine_distance, init_db
from .models import (
    AuthResponse,
    ChangePasswordRequest,
    CheckinRequest,
    CheckinResponse,
    EventCreate,
    EventResponse,
    EventUpdate,
    ReportRequest,
    ReportResponse,
    RSVPResponse,
    SeedRequest,
    SessionInfo,
    UserLogin,
    UserRegister,
)
from .seeder import seed_all_bangalore_areas, seed_events_around

app = FastAPI(
    title="NearNow API",
    description=(
        "Location-based discovery system for temporary and local activities around you. "
        "Protected with scrypt password hashing, revocable server-side sessions, CSRF protection, "
        "rate limiting, account lockout, and role-based access control (RBAC)."
    ),
    version="2.0.0",
)

# Tightened CORS (explicit origins only — never wildcard '*' with credentials)
_default_origins = [
    f"http://{host}:{port}"
    for host in ("127.0.0.1", "localhost")
    for port in range(8000, 8015)
]
_env_origins = [
    o.strip().rstrip("/")
    for o in os.environ.get("NEARNOW_CORS_ORIGINS", "").split(",")
    if o.strip()
]
ALLOWED_ORIGINS = list(dict.fromkeys(_default_origins + _env_origins))

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "X-CSRF-Token", "X-Auth-Mode"],
)


# Security Headers Middleware
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "geolocation=(self)")
    if request.url.path.startswith("/api/auth/"):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, private"
        response.headers["Pragma"] = "no-cache"
    return response


STATIC_DIR = Path(__file__).parent.parent / "static"

# Category to Emoji mapping
CATEGORY_EMOJIS = {
    "live_music": "🎸",
    "sports": "⚽",
    "market": "🛍️",
    "exhibition": "🎨",
    "college": "🎓",
    "food": "🍜",
    "community": "🤝",
    "other": "📍",
}

# Trust & Anti-Fake Thresholds
CHECKIN_MAX_METERS = 300
VERIFIED_LIVE_THRESHOLD = 3
AUTO_HIDE_REPORTS_THRESHOLD = 3
MAX_POSTS_PER_DAY_UNVERIFIED = 5
MAX_EVENT_DURATION_HOURS = 24
ALLOWED_REPORT_REASONS = {"fake_event", "wrong_location", "spam_scam", "already_ended", "other"}
SUSPICIOUS_URL_TOKENS = ("bit.ly/", "tinyurl.com/", "t.me/", "rb.gy/", "cutt.ly/", "shorturl.at/", "free-crypto", "win-prize")


def compute_trust_info(
    is_demo: bool,
    is_hidden: bool,
    creator_verified: bool,
    checkin_count: int,
    report_count: int,
):
    """Classify an event's real-world trustworthiness badge."""
    if is_hidden:
        return "hidden", "Hidden (Flagged)"
    if is_demo:
        return "demo", "Sample Demo"
    if checkin_count >= VERIFIED_LIVE_THRESHOLD:
        return "verified_live", f"Verified Live ({checkin_count})"
    if report_count >= 1:
        return "flagged", f"Flagged ({report_count} report{'s' if report_count != 1 else ''})"
    if creator_verified:
        return "verified_host", "Verified Host"
    return "community", "Community Post"


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _iso_utc(dt: datetime) -> str:
    return dt.replace(microsecond=0).isoformat()


def _parse_iso_utc(ts: Optional[str]) -> Optional[datetime]:
    if not ts:
        return None
    try:
        dt = datetime.fromisoformat(ts)
        return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)
    except Exception:
        return None


def _wants_bearer_token(request: Request) -> bool:
    return request.headers.get("X-Auth-Mode", "").lower() == "bearer"


@app.on_event("startup")
def on_startup():
    init_db()
    seed_all_bangalore_areas()


def compute_event_status(starts_at_str: str, ends_at_str: str):
    now = datetime.now()
    try:
        starts_at = datetime.fromisoformat(starts_at_str)
        ends_at = datetime.fromisoformat(ends_at_str)
    except Exception:
        return "upcoming", "📅 Scheduled"

    if starts_at <= now <= ends_at:
        diff_mins = int((ends_at - now).total_seconds() // 60)
        if diff_mins < 60:
            badge = f"🟢 Ends in {diff_mins}m"
        else:
            hours = diff_mins // 60
            mins = diff_mins % 60
            badge = f"🟢 Ends in {hours}h {mins}m"
        return "ongoing", badge

    elif now < starts_at:
        diff_mins = int((starts_at - now).total_seconds() // 60)
        if diff_mins <= 120:
            return "starting_soon", f"🟡 Starts in {diff_mins}m"
        elif starts_at.date() == now.date():
            return "later_today", f"⚪ Today at {starts_at.strftime('%I:%M %p')}"
        elif starts_at.date() == (now + timedelta(days=1)).date():
            return "tomorrow", f"📅 Tomorrow at {starts_at.strftime('%I:%M %p')}"
        else:
            return "upcoming", f"📅 {starts_at.strftime('%a, %b %d')}"
    else:
        return "ended", "⌛ Ended"


# =====================================================================
# AUTHENTICATION & ACCOUNT ENDPOINTS
# =====================================================================

@app.post("/api/auth/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register_user(payload: UserRegister, request: Request, response: Response):
    verify_same_origin(request)
    rate_limiter.check("register", get_client_ip(request), limit=5, window_seconds=600)

    email = normalize_email(payload.email)
    display_name = payload.display_name.strip()
    if len(display_name) < 2:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Display name must be at least 2 characters.",
        )

    validate_password_strength(payload.password, email=email, display_name=display_name)

    pw_hash = hash_password(payload.password)
    user_id = f"usr_{uuid.uuid4().hex[:12]}"
    role = "admin" if is_admin_email(email) else "user"
    now_iso = _iso_utc(_utc_now())

    conn = get_db()
    try:
        conn.execute(
            """
            INSERT INTO users (id, email, display_name, password_hash, role, is_active, created_at, last_login_at)
            VALUES (?, ?, ?, ?, ?, 1, ?, ?)
            """,
            (user_id, email, display_name, pw_hash, role, now_iso, now_iso),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        log_audit_event("register_duplicate", request=request, email=email)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists. Please sign in instead.",
        )
    conn.close()

    _, raw_token, csrf_token, expires_at = create_session(user_id, request)
    set_auth_cookies(response, request, raw_token, csrf_token)
    log_audit_event("register", request=request, user_id=user_id, email=email, detail=f"role={role}")

    user_obj = {
        "id": user_id,
        "email": email,
        "display_name": display_name,
        "role": role,
        "created_at": now_iso,
        "last_login_at": now_iso,
    }
    return AuthResponse(
        user=user_obj,
        csrf_token=csrf_token,
        token=raw_token if _wants_bearer_token(request) else None,
        expires_at=expires_at,
        message="Account created and signed in successfully.",
    )


@app.post("/api/auth/login", response_model=AuthResponse)
def login_user(payload: UserLogin, request: Request, response: Response):
    verify_same_origin(request)
    rate_limiter.check("login", get_client_ip(request), limit=10, window_seconds=300)

    email = normalize_email(payload.email)
    now = _utc_now()
    now_iso = _iso_utc(now)

    conn = get_db()
    row = conn.execute(
        """
        SELECT id, email, display_name, password_hash, role, is_active,
               failed_attempts, locked_until, created_at, last_login_at
        FROM users
        WHERE email = ?
        """,
        (email,),
    ).fetchone()

    # Non-existent account: spend equivalent scrypt time to mitigate timing enumeration
    if not row:
        conn.close()
        dummy_verify(payload.password)
        log_audit_event("login_failed", request=request, email=email, detail="unknown_user")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    # Check active status
    if not row["is_active"]:
        conn.close()
        dummy_verify(payload.password)
        log_audit_event("login_failed", request=request, user_id=row["id"], email=email, detail="inactive_user")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account has been disabled. Contact an administrator.",
        )

    # Check account lockout
    locked_until = _parse_iso_utc(row["locked_until"])
    if locked_until and locked_until > now:
        conn.close()
        mins_left = max(1, int((locked_until - now).total_seconds() // 60) + 1)
        log_audit_event("login_blocked_locked", request=request, user_id=row["id"], email=email)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Account temporarily locked due to failed attempts. Try again in {mins_left} minute(s).",
            headers={"Retry-After": str(int((locked_until - now).total_seconds()) + 1)},
        )

    # Verify password in constant time
    if not verify_password(payload.password, row["password_hash"]):
        new_attempts = (row["failed_attempts"] or 0) + 1
        lock_ts = None
        event_type = "login_failed"
        detail = f"attempt={new_attempts}"
        if new_attempts >= MAX_FAILED_ATTEMPTS:
            lock_ts = _iso_utc(now + timedelta(minutes=LOCKOUT_MINUTES))
            event_type = "account_locked"
            detail = f"locked_until={lock_ts}"
        conn.execute(
            "UPDATE users SET failed_attempts = ?, locked_until = ? WHERE id = ?",
            (new_attempts, lock_ts, row["id"]),
        )
        conn.commit()
        conn.close()
        log_audit_event(event_type, request=request, user_id=row["id"], email=email, detail=detail)
        if lock_ts:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Account temporarily locked for {LOCKOUT_MINUTES} minutes after too many failed attempts.",
                headers={"Retry-After": str(LOCKOUT_MINUTES * 60)},
            )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    # Success: reset lockout counters & update last_login_at
    conn.execute(
        "UPDATE users SET failed_attempts = 0, locked_until = NULL, last_login_at = ? WHERE id = ?",
        (now_iso, row["id"]),
    )
    conn.commit()
    conn.close()

    _, raw_token, csrf_token, expires_at = create_session(row["id"], request)
    set_auth_cookies(response, request, raw_token, csrf_token)
    log_audit_event("login_success", request=request, user_id=row["id"], email=email)

    user_obj = {
        "id": row["id"],
        "email": row["email"],
        "display_name": row["display_name"],
        "role": row["role"],
        "created_at": row["created_at"],
        "last_login_at": now_iso,
    }
    return AuthResponse(
        user=user_obj,
        csrf_token=csrf_token,
        token=raw_token if _wants_bearer_token(request) else None,
        expires_at=expires_at,
        message="Signed in successfully.",
    )


@app.post("/api/auth/logout")
def logout_user(request: Request, response: Response):
    user = get_current_user_optional(request)
    if user:
        # Enforce CSRF when logging out via cookie to prevent logout-CSRF
        if user["auth_source"] == "cookie":
            get_current_user(request)
        revoke_session_by_token(user["raw_token"])
        log_audit_event("logout", request=request, user_id=user["id"], email=user["email"])
    clear_auth_cookies(response, request)
    return {"status": "ok", "message": "Signed out successfully."}


@app.post("/api/auth/logout-all")
def logout_all_sessions(request: Request, response: Response, user: dict = Depends(get_current_user)):
    count = revoke_all_user_sessions(user["id"])
    clear_auth_cookies(response, request)
    log_audit_event("logout_all", request=request, user_id=user["id"], email=user["email"], detail=f"revoked={count}")
    return {"status": "ok", "revoked_sessions": count, "message": "Signed out from all devices."}


@app.get("/api/auth/me")
def get_me(user: dict = Depends(get_current_user)):
    conn = get_db()
    active_sessions = conn.execute(
        "SELECT COUNT(*) FROM sessions WHERE user_id = ? AND revoked_at IS NULL AND expires_at > ?",
        (user["id"], _iso_utc(_utc_now())),
    ).fetchone()[0]
    my_events_count = conn.execute(
        "SELECT COUNT(*) FROM events WHERE creator_id = ?",
        (user["id"],),
    ).fetchone()[0]
    conn.close()
    return {
        "user": public_user(user),
        "csrf_token": user["csrf_token"],
        "active_sessions": active_sessions,
        "events_created": my_events_count,
    }


@app.get("/api/auth/sessions", response_model=list[SessionInfo])
def list_sessions(user: dict = Depends(get_current_user)):
    conn = get_db()
    rows = conn.execute(
        """
        SELECT id, ip_address, user_agent, created_at, last_seen_at, expires_at
        FROM sessions
        WHERE user_id = ? AND revoked_at IS NULL AND expires_at > ?
        ORDER BY last_seen_at DESC
        """,
        (user["id"], _iso_utc(_utc_now())),
    ).fetchall()
    conn.close()
    return [
        SessionInfo(
            id=r["id"],
            ip_address=r["ip_address"],
            user_agent=r["user_agent"],
            created_at=r["created_at"],
            last_seen_at=r["last_seen_at"],
            expires_at=r["expires_at"],
            is_current=(r["id"] == user["session_id"]),
        )
        for r in rows
    ]


@app.delete("/api/auth/sessions/{session_id}")
def revoke_session(session_id: str, request: Request, response: Response, user: dict = Depends(get_current_user)):
    conn = get_db()
    cur = conn.execute(
        "UPDATE sessions SET revoked_at = ? WHERE id = ? AND user_id = ? AND revoked_at IS NULL",
        (_iso_utc(_utc_now()), session_id, user["id"]),
    )
    changed = cur.rowcount
    conn.commit()
    conn.close()
    if changed == 0:
        raise HTTPException(status_code=404, detail="Active session not found.")
    if session_id == user["session_id"]:
        clear_auth_cookies(response, request)
    log_audit_event("session_revoked", request=request, user_id=user["id"], email=user["email"], detail=session_id)
    return {"status": "ok", "message": "Session revoked."}


@app.post("/api/auth/change-password", response_model=AuthResponse)
def change_password(
    payload: ChangePasswordRequest,
    request: Request,
    response: Response,
    user: dict = Depends(get_current_user),
):
    rate_limiter.check("change_password", get_client_ip(request), limit=5, window_seconds=600)

    conn = get_db()
    row = conn.execute("SELECT password_hash FROM users WHERE id = ?", (user["id"],)).fetchone()
    if not row or not verify_password(payload.current_password, row["password_hash"]):
        conn.close()
        log_audit_event("password_change_failed", request=request, user_id=user["id"], email=user["email"])
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Current password is incorrect.",
        )

    if payload.new_password == payload.current_password:
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="New password must be different from your current password.",
        )

    validate_password_strength(payload.new_password, email=user["email"], display_name=user["display_name"])

    new_hash = hash_password(payload.new_password)
    conn.execute("UPDATE users SET password_hash = ? WHERE id = ?", (new_hash, user["id"]))
    conn.commit()
    conn.close()

    # Revoke every old session (including current) and issue a freshly rotated session
    revoked = revoke_all_user_sessions(user["id"])
    _, raw_token, csrf_token, expires_at = create_session(user["id"], request)
    set_auth_cookies(response, request, raw_token, csrf_token)
    log_audit_event(
        "password_changed",
        request=request,
        user_id=user["id"],
        email=user["email"],
        detail=f"revoked={revoked}",
    )

    return AuthResponse(
        user=public_user(user),
        csrf_token=csrf_token,
        token=raw_token if _wants_bearer_token(request) else None,
        expires_at=expires_at,
        message="Password updated. All other sessions have been signed out.",
    )


# =====================================================================
# EVENT DISCOVERY & MANAGEMENT ENDPOINTS
# =====================================================================

@app.get("/api/events")
def get_events(
    lat: float = Query(..., ge=-90.0, le=90.0, description="User latitude"),
    lng: float = Query(..., ge=-180.0, le=180.0, description="User longitude"),
    radius_km: float = Query(5.0, ge=0.1, le=50.0, description="Discovery radius in kilometers"),
    category: Optional[str] = Query("all", description="Category filter"),
    time_filter: Optional[str] = Query("all", description="all, now, today, upcoming"),
    search: Optional[str] = Query(None, max_length=100, description="Optional text search"),
    user: Optional[dict] = Depends(get_current_user_optional),
):
    conn = get_db()
    cursor = conn.cursor()

    query = """
        SELECT e.*, u.is_verified AS creator_verified,
               haversine(e.latitude, e.longitude, ?, ?) AS distance_km
        FROM events e
        LEFT JOIN users u ON u.id = e.creator_id
        WHERE haversine(e.latitude, e.longitude, ?, ?) <= ?
    """
    params = [lat, lng, lat, lng, radius_km]

    # Hide auto-flagged/moderated events from regular users
    if not user or user.get("role") != "admin":
        query += " AND COALESCE(e.is_hidden, 0) = 0"

    if category and category != "all":
        query += " AND e.category = ?"
        params.append(category)

    if search:
        query += " AND (e.title LIKE ? OR e.description LIKE ? OR e.location_name LIKE ?)"
        term = f"%{search}%"
        params.extend([term, term, term])

    query += " ORDER BY distance_km ASC"

    cursor.execute(query, params)
    rows = cursor.fetchall()

    # Load authenticated user's RSVPs, check-ins, and reports
    going_ids = set()
    checked_in_ids = set()
    reported_ids = set()
    if user:
        going_ids = {
            r["event_id"] for r in cursor.execute("SELECT event_id FROM rsvps WHERE user_id = ?", (user["id"],)).fetchall()
        }
        checked_in_ids = {
            r["event_id"] for r in cursor.execute("SELECT event_id FROM checkins WHERE user_id = ?", (user["id"],)).fetchall()
        }
        reported_ids = {
            r["event_id"] for r in cursor.execute("SELECT event_id FROM reports WHERE user_id = ?", (user["id"],)).fetchall()
        }

    conn.close()

    events = []
    now = datetime.now()

    for row in rows:
        d = dict(row)
        status_code, time_badge = compute_event_status(d["starts_at"], d["ends_at"])

        # Apply time filtering
        if time_filter == "now" and status_code != "ongoing":
            continue
        elif time_filter == "today":
            try:
                st = datetime.fromisoformat(d["starts_at"])
                if st.date() != now.date() and status_code != "ongoing":
                    continue
            except Exception:
                pass
        elif time_filter == "ended_hidden" and status_code == "ended":
            continue

        is_demo = bool(d.get("is_demo", 0))
        is_hidden = bool(d.get("is_hidden", 0))
        creator_verified = bool(d.get("creator_verified", 0))
        checkin_count = int(d.get("checkin_count") or 0)
        report_count = int(d.get("report_count") or 0)
        trust_status, trust_label = compute_trust_info(
            is_demo=is_demo,
            is_hidden=is_hidden,
            creator_verified=creator_verified,
            checkin_count=checkin_count,
            report_count=report_count,
        )

        d["status"] = status_code
        d["time_badge"] = time_badge
        d["distance_km"] = round(d["distance_km"], 2)
        d["is_user_going"] = d["id"] in going_ids
        d["is_owner"] = bool(
            user and (user["role"] == "admin" or (d.get("creator_id") and d["creator_id"] == user["id"]))
        )
        d["is_demo"] = is_demo
        d["is_hidden"] = is_hidden
        d["creator_verified"] = creator_verified
        d["checkin_count"] = checkin_count
        d["report_count"] = report_count
        d["user_checked_in"] = d["id"] in checked_in_ids
        d["user_reported"] = d["id"] in reported_ids
        d["trust_status"] = trust_status
        d["trust_label"] = trust_label
        events.append(d)

    # Prioritize active & upcoming events first, sorted by proximity
    status_priority = {"ongoing": 0, "starting_soon": 1, "later_today": 2, "tomorrow": 3, "upcoming": 4, "ended": 5}
    events.sort(key=lambda e: (status_priority.get(e["status"], 3), e["distance_km"]))

    return {
        "count": len(events),
        "radius_km": radius_km,
        "center": {"lat": lat, "lng": lng},
        "events": events,
    }


@app.post("/api/events", response_model=EventResponse)
def create_event(event_in: EventCreate, user: dict = Depends(get_current_user)):
    category = event_in.category if event_in.category in CATEGORY_EMOJIS else "other"
    try:
        st = datetime.fromisoformat(event_in.starts_at)
        et = datetime.fromisoformat(event_in.ends_at)
        if et <= st:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="End time must be after start time.",
            )
        if (et - st).total_seconds() > MAX_EVENT_DURATION_HOURS * 3600:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Temporary activities cannot exceed {MAX_EVENT_DURATION_HOURS} hours.",
            )
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid ISO timestamp format for starts_at / ends_at.",
        )

    # Anti-spam: block suspicious shortened/scam links in title or description
    combined_text = f"{event_in.title} {event_in.description or ''}".lower()
    if any(tok in combined_text for tok in SUSPICIOUS_URL_TOKENS):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Suspicious shortened or scam-flagged links are not allowed in activity listings.",
        )

    event_id = f"evt_{uuid.uuid4().hex[:8]}"
    emoji = CATEGORY_EMOJIS.get(category, "📍")
    now_str = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    # Always bind ownership & author identity to the authenticated account
    creator_name = user["display_name"]
    creator_verified = bool(user.get("is_verified", False))

    conn = get_db()
    cursor = conn.cursor()

    # Anti-spam: daily posting cap for unverified regular accounts
    if user.get("role") != "admin" and not creator_verified:
        day_ago = (datetime.now() - timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%S")
        recent_count = cursor.execute(
            "SELECT COUNT(*) FROM events WHERE creator_id = ? AND created_at >= ?",
            (user["id"], day_ago),
        ).fetchone()[0]
        if recent_count >= MAX_POSTS_PER_DAY_UNVERIFIED:
            conn.close()
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Daily limit reached ({MAX_POSTS_PER_DAY_UNVERIFIED} activities per 24 hours for unverified accounts).",
            )

    # Anti-spam: duplicate title + location by same creator
    dup = cursor.execute(
        """
        SELECT id FROM events
        WHERE creator_id = ? AND LOWER(title) = LOWER(?) AND LOWER(location_name) = LOWER(?) AND ends_at > ?
        """,
        (user["id"], event_in.title.strip(), event_in.location_name.strip(), now_str),
    ).fetchone()
    if dup:
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already have an active activity with this exact title and spot.",
        )

    cursor.execute(
        """
        INSERT INTO events
        (id, title, description, category, emoji, latitude, longitude, location_name,
         starts_at, ends_at, attendees, creator_name, creator_id, tags, is_demo, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?, ?, 0, ?)
        """,
        (
            event_id,
            event_in.title.strip(),
            (event_in.description or "").strip(),
            category,
            emoji,
            event_in.latitude,
            event_in.longitude,
            event_in.location_name.strip(),
            event_in.starts_at,
            event_in.ends_at,
            creator_name,
            user["id"],
            event_in.tags or f"#{category}",
            now_str,
        ),
    )
    # Record creator's initial RSVP in the rsvps table
    cursor.execute(
        "INSERT OR IGNORE INTO rsvps (event_id, user_id, created_at) VALUES (?, ?, ?)",
        (event_id, user["id"], _iso_utc(_utc_now())),
    )
    conn.commit()
    conn.close()

    status_code, time_badge = compute_event_status(event_in.starts_at, event_in.ends_at)
    trust_status, trust_label = compute_trust_info(False, False, creator_verified, 0, 0)

    return EventResponse(
        id=event_id,
        title=event_in.title.strip(),
        description=(event_in.description or "").strip(),
        category=category,
        emoji=emoji,
        latitude=event_in.latitude,
        longitude=event_in.longitude,
        location_name=event_in.location_name.strip(),
        starts_at=event_in.starts_at,
        ends_at=event_in.ends_at,
        attendees=1,
        creator_name=creator_name,
        creator_id=user["id"],
        tags=event_in.tags or f"#{category}",
        created_at=now_str,
        distance_km=0.0,
        status=status_code,
        time_badge=time_badge,
        is_user_going=True,
        is_owner=True,
        is_demo=False,
        is_hidden=False,
        creator_verified=creator_verified,
        checkin_count=0,
        report_count=0,
        user_checked_in=False,
        user_reported=False,
        trust_status=trust_status,
        trust_label=trust_label,
    )


@app.put("/api/events/{event_id}", response_model=EventResponse)
def update_event(event_id: str, event_in: EventUpdate, user: dict = Depends(get_current_user)):
    conn = get_db()
    row = conn.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Event not found")

    if user["role"] != "admin" and row["creator_id"] != user["id"]:
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only edit activities that you created.",
        )

    updates = {}
    if event_in.title is not None:
        updates["title"] = event_in.title.strip()
    if event_in.description is not None:
        updates["description"] = event_in.description.strip()
    if event_in.category is not None:
        cat = event_in.category if event_in.category in CATEGORY_EMOJIS else "other"
        updates["category"] = cat
        updates["emoji"] = CATEGORY_EMOJIS.get(cat, "📍")
    if event_in.latitude is not None:
        updates["latitude"] = event_in.latitude
    if event_in.longitude is not None:
        updates["longitude"] = event_in.longitude
    if event_in.location_name is not None:
        updates["location_name"] = event_in.location_name.strip()
    if event_in.starts_at is not None:
        updates["starts_at"] = event_in.starts_at
    if event_in.ends_at is not None:
        updates["ends_at"] = event_in.ends_at
    if event_in.tags is not None:
        updates["tags"] = event_in.tags

    if updates:
        set_clause = ", ".join(f"{col} = ?" for col in updates)
        conn.execute(f"UPDATE events SET {set_clause} WHERE id = ?", list(updates.values()) + [event_id])
        conn.commit()

    updated = dict(conn.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone())
    is_going = (
        conn.execute("SELECT 1 FROM rsvps WHERE event_id = ? AND user_id = ?", (event_id, user["id"])).fetchone()
        is not None
    )
    conn.close()

    status_code, time_badge = compute_event_status(updated["starts_at"], updated["ends_at"])
    updated["status"] = status_code
    updated["time_badge"] = time_badge
    updated["distance_km"] = 0.0
    updated["is_user_going"] = is_going
    updated["is_owner"] = True
    return EventResponse(**updated)


@app.delete("/api/events/{event_id}")
def delete_event(event_id: str, user: dict = Depends(get_current_user)):
    conn = get_db()
    row = conn.execute("SELECT id, creator_id FROM events WHERE id = ?", (event_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Event not found")

    if user["role"] != "admin" and row["creator_id"] != user["id"]:
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete activities that you created.",
        )

    conn.execute("DELETE FROM events WHERE id = ?", (event_id,))
    conn.commit()
    conn.close()
    return {"status": "ok", "event_id": event_id, "message": "Activity deleted."}


@app.post("/api/events/{event_id}/attend", response_model=RSVPResponse)
def attend_event(event_id: str, user: dict = Depends(get_current_user)):
    conn = get_db()
    cursor = conn.cursor()

    event_row = cursor.execute("SELECT id, attendees FROM events WHERE id = ?", (event_id,)).fetchone()
    if not event_row:
        conn.close()
        raise HTTPException(status_code=404, detail="Event not found")

    try:
        cursor.execute(
            "INSERT INTO rsvps (event_id, user_id, created_at) VALUES (?, ?, ?)",
            (event_id, user["id"], _iso_utc(_utc_now())),
        )
        cursor.execute("UPDATE events SET attendees = attendees + 1 WHERE id = ?", (event_id,))
        conn.commit()
        new_count = cursor.execute("SELECT attendees FROM events WHERE id = ?", (event_id,)).fetchone()["attendees"]
        msg = "You're marked as attending! See you there."
    except sqlite3.IntegrityError:
        # Duplicate RSVP blocked server-side by UNIQUE(event_id, user_id)
        new_count = event_row["attendees"]
        msg = "You are already attending this event."

    conn.close()
    return RSVPResponse(
        event_id=event_id,
        attendees=new_count,
        is_user_going=True,
        message=msg,
    )


@app.delete("/api/events/{event_id}/attend", response_model=RSVPResponse)
def cancel_attendance(event_id: str, user: dict = Depends(get_current_user)):
    conn = get_db()
    cursor = conn.cursor()

    event_row = cursor.execute("SELECT id, attendees FROM events WHERE id = ?", (event_id,)).fetchone()
    if not event_row:
        conn.close()
        raise HTTPException(status_code=404, detail="Event not found")

    cur = cursor.execute("DELETE FROM rsvps WHERE event_id = ? AND user_id = ?", (event_id, user["id"]))
    if cur.rowcount > 0:
        cursor.execute("UPDATE events SET attendees = MAX(0, attendees - 1) WHERE id = ?", (event_id,))
        conn.commit()
        msg = "RSVP removed."
    else:
        msg = "You were not attending this event."

    new_count = cursor.execute("SELECT attendees FROM events WHERE id = ?", (event_id,)).fetchone()["attendees"]
    conn.close()
    return RSVPResponse(
        event_id=event_id,
        attendees=new_count,
        is_user_going=False,
        message=msg,
    )


# =====================================================================
# TRUST, GPS CHECK-IN, FAKE REPORTING & ADMIN MODERATION ENDPOINTS
# =====================================================================

@app.post("/api/events/{event_id}/checkin", response_model=CheckinResponse)
def checkin_event(event_id: str, req: CheckinRequest, user: dict = Depends(get_current_user)):
    """Physically confirm an activity is real using GPS (must be within 300m)."""
    conn = get_db()
    cursor = conn.cursor()
    row = cursor.execute(
        """
        SELECT e.id, e.latitude, e.longitude, e.is_demo, e.is_hidden, e.checkin_count, e.report_count,
               COALESCE(u.is_verified, 0) AS creator_verified
        FROM events e
        LEFT JOIN users u ON u.id = e.creator_id
        WHERE e.id = ?
        """,
        (event_id,),
    ).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Event not found")
    if row["is_demo"]:
        conn.close()
        raise HTTPException(status_code=400, detail="Sample demo events cannot be GPS-verified.")

    dist_km = haversine_distance(req.latitude, req.longitude, row["latitude"], row["longitude"])
    dist_m = int(round(dist_km * 1000))
    if dist_m > CHECKIN_MAX_METERS:
        conn.close()
        raise HTTPException(
            status_code=400,
            detail=f"You are {dist_m} m away. Move within {CHECKIN_MAX_METERS} m of the pin to confirm it's live.",
        )

    try:
        cursor.execute(
            """
            INSERT INTO checkins (event_id, user_id, user_lat, user_lng, distance_m, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (event_id, user["id"], req.latitude, req.longitude, dist_m, _iso_utc(_utc_now())),
        )
        cursor.execute("UPDATE events SET checkin_count = checkin_count + 1 WHERE id = ?", (event_id,))
        conn.commit()
        new_count = cursor.execute("SELECT checkin_count FROM events WHERE id = ?", (event_id,)).fetchone()["checkin_count"]
        msg = (
            f"Verified live! ({new_count} on-site confirmations)"
            if new_count >= VERIFIED_LIVE_THRESHOLD
            else f"Checked in from {dist_m} m away! ({VERIFIED_LIVE_THRESHOLD - new_count} more needed for Verified Live badge)"
        )
    except sqlite3.IntegrityError:
        new_count = int(row["checkin_count"] or 0)
        msg = "You have already confirmed this activity on-site."

    trust_status, trust_label = compute_trust_info(
        is_demo=False,
        is_hidden=bool(row["is_hidden"]),
        creator_verified=bool(row["creator_verified"]),
        checkin_count=new_count,
        report_count=int(row["report_count"] or 0),
    )
    conn.close()
    return CheckinResponse(
        event_id=event_id,
        checkin_count=new_count,
        distance_m=dist_m,
        trust_status=trust_status,
        trust_label=trust_label,
        message=msg,
    )


@app.post("/api/events/{event_id}/report", response_model=ReportResponse)
def report_event(event_id: str, req: ReportRequest, user: dict = Depends(get_current_user)):
    """Flag a suspicious/fake/spam activity. Auto-hides after 3 distinct reports."""
    reason = req.reason.strip().lower()
    if reason not in ALLOWED_REPORT_REASONS:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid reason. Must be one of: {', '.join(sorted(ALLOWED_REPORT_REASONS))}.",
        )

    conn = get_db()
    cursor = conn.cursor()
    row = cursor.execute(
        """
        SELECT e.id, e.creator_id, e.is_demo, e.is_hidden, e.checkin_count, e.report_count,
               COALESCE(u.is_verified, 0) AS creator_verified
        FROM events e
        LEFT JOIN users u ON u.id = e.creator_id
        WHERE e.id = ?
        """,
        (event_id,),
    ).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Event not found")
    if row["is_demo"]:
        conn.close()
        raise HTTPException(status_code=400, detail="Sample demo events cannot be reported.")
    if row["creator_id"] == user["id"]:
        conn.close()
        raise HTTPException(status_code=400, detail="You cannot report your own activity. Delete it instead.")

    is_hidden = bool(row["is_hidden"])
    try:
        cursor.execute(
            """
            INSERT INTO reports (event_id, user_id, reason, details, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (event_id, user["id"], reason, (req.details or "").strip(), _iso_utc(_utc_now())),
        )
        new_count = int(row["report_count"] or 0) + 1
        if new_count >= AUTO_HIDE_REPORTS_THRESHOLD and not is_hidden:
            is_hidden = True
            cursor.execute(
                "UPDATE events SET report_count = ?, is_hidden = 1, hidden_reason = 'auto_flagged' WHERE id = ?",
                (new_count, event_id),
            )
            msg = f"Report recorded ({new_count}). Activity auto-hidden pending admin review."
        else:
            cursor.execute("UPDATE events SET report_count = ? WHERE id = ?", (new_count, event_id))
            msg = f"Report recorded ({new_count}/{AUTO_HIDE_REPORTS_THRESHOLD} to auto-hide). Thanks for keeping NearNow safe."
        conn.commit()
    except sqlite3.IntegrityError:
        new_count = int(row["report_count"] or 0)
        msg = "You have already reported this activity."

    trust_status, trust_label = compute_trust_info(
        is_demo=False,
        is_hidden=is_hidden,
        creator_verified=bool(row["creator_verified"]),
        checkin_count=int(row["checkin_count"] or 0),
        report_count=new_count,
    )
    conn.close()
    return ReportResponse(
        event_id=event_id,
        report_count=new_count,
        is_hidden=is_hidden,
        trust_status=trust_status,
        trust_label=trust_label,
        message=msg,
    )


@app.get("/api/admin/moderation")
def admin_moderation_overview(admin: dict = Depends(require_admin)):
    """Admin-only view of flagged/hidden activities and host verification roster."""
    conn = get_db()
    flagged_rows = conn.execute(
        """
        SELECT e.id, e.title, e.location_name, e.creator_name, e.creator_id,
               e.report_count, e.checkin_count, e.is_hidden, e.hidden_reason, e.created_at
        FROM events e
        WHERE e.report_count > 0 OR e.is_hidden = 1
        ORDER BY e.is_hidden DESC, e.report_count DESC, e.created_at DESC
        """
    ).fetchall()

    flagged = []
    for r in flagged_rows:
        item = dict(r)
        reasons = conn.execute(
            "SELECT reason, details, created_at FROM reports WHERE event_id = ? ORDER BY created_at DESC",
            (r["id"],),
        ).fetchall()
        item["reports"] = [dict(x) for x in reasons]
        flagged.append(item)

    user_rows = conn.execute(
        """
        SELECT u.id, u.email, u.display_name, u.role, u.is_verified, u.is_active, u.created_at,
               (SELECT COUNT(*) FROM events e WHERE e.creator_id = u.id) AS events_created,
               (SELECT COALESCE(SUM(e.report_count), 0) FROM events e WHERE e.creator_id = u.id) AS reports_received
        FROM users u
        ORDER BY u.role DESC, u.is_verified DESC, u.created_at DESC
        """
    ).fetchall()
    conn.close()

    return {
        "flagged_events": flagged,
        "users": [dict(u) for u in user_rows],
    }


@app.post("/api/admin/events/{event_id}/restore")
def admin_restore_event(event_id: str, admin: dict = Depends(require_admin)):
    """Admin clears false reports and restores an auto-hidden event to the map."""
    conn = get_db()
    row = conn.execute("SELECT id FROM events WHERE id = ?", (event_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Event not found")
    conn.execute("DELETE FROM reports WHERE event_id = ?", (event_id,))
    conn.execute("UPDATE events SET is_hidden = 0, hidden_reason = NULL, report_count = 0 WHERE id = ?", (event_id,))
    conn.commit()
    conn.close()
    return {"status": "ok", "event_id": event_id, "message": "Reports cleared and activity restored."}


@app.post("/api/admin/users/{user_id}/verify")
def admin_toggle_verify_user(user_id: str, admin: dict = Depends(require_admin)):
    """Admin toggles Verified Host badge on a user account."""
    conn = get_db()
    row = conn.execute("SELECT id, display_name, is_verified FROM users WHERE id = ?", (user_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="User not found")
    new_val = 0 if row["is_verified"] else 1
    conn.execute("UPDATE users SET is_verified = ? WHERE id = ?", (new_val, user_id))
    conn.commit()
    conn.close()
    return {
        "status": "ok",
        "user_id": user_id,
        "is_verified": bool(new_val),
        "message": f"{row['display_name']} is now {'a Verified Host ✓' if new_val else 'unverified'}.",
    }


@app.post("/api/events/seed")
def seed_events(req: SeedRequest, admin: dict = Depends(require_admin)):
    count = min(max(req.count or 8, 3), 20)
    created = seed_events_around(req.latitude, req.longitude, count=count)
    return {
        "status": "success",
        "message": f"Generated {len(created)} temporary activities around coordinates ({req.latitude:.4f}, {req.longitude:.4f})",
        "events": created,
    }


@app.get("/api/categories")
def get_categories():
    return [
        {"id": "all", "name": "All Activities", "emoji": "⚡"},
        {"id": "live_music", "name": "Live Music & Gigs", "emoji": "🎸"},
        {"id": "sports", "name": "Sports & Pickups", "emoji": "⚽"},
        {"id": "market", "name": "Markets & Pop-ups", "emoji": "🛍️"},
        {"id": "exhibition", "name": "Art & Exhibits", "emoji": "🎨"},
        {"id": "college", "name": "College & Campus", "emoji": "🎓"},
        {"id": "food", "name": "Food & Trucks", "emoji": "🍜"},
        {"id": "community", "name": "Community & Meetups", "emoji": "🤝"},
    ]


# Serve Static Files
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/styles.css")
def get_root_styles():
    return FileResponse(STATIC_DIR / "styles.css")


@app.get("/app.js")
def get_root_js():
    return FileResponse(STATIC_DIR / "app.js")


@app.get("/login")
@app.get("/signin")
@app.get("/signup")
@app.get("/register")
@app.get("/auth")
def serve_auth_page(request: Request):
    user = get_current_user_optional(request)
    if user:
        return RedirectResponse(url="/app", status_code=302)
    auth_file = STATIC_DIR / "auth.html"
    if auth_file.exists():
        return FileResponse(auth_file, headers={"Cache-Control": "no-cache, no-store, must-revalidate"})
    return {"message": "Auth page missing."}


@app.get("/app")
@app.get("/map")
def serve_main_app(request: Request):
    user = get_current_user_optional(request)
    if not user:
        return RedirectResponse(url="/", status_code=302)
    index_file = STATIC_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file, headers={"Cache-Control": "no-cache, no-store, must-revalidate"})
    return {"message": "NearNow API running. Create static/index.html to view UI."}


@app.get("/")
def serve_index(request: Request):
    # Auth-first home page: show split-screen login/signup until authenticated
    user = get_current_user_optional(request)
    if not user:
        auth_file = STATIC_DIR / "auth.html"
        if auth_file.exists():
            return FileResponse(auth_file, headers={"Cache-Control": "no-cache, no-store, must-revalidate"})
    index_file = STATIC_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file, headers={"Cache-Control": "no-cache, no-store, must-revalidate"})
    return {"message": "NearNow API running. Create static/index.html to view UI."}
