import math
import sqlite3
from pathlib import Path

DB_DIR = Path(__file__).parent.parent / "data"
DB_PATH = DB_DIR / "nearnow.db"


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate the great-circle distance between two points on the Earth in kilometers."""
    if lat1 is None or lon1 is None or lat2 is None or lon2 is None:
        return 999999.0
    R = 6371.0  # Earth's radius in km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return round(R * c, 3)


def get_db():
    DB_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=10.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    # Register haversine function with SQLite connection
    conn.create_function("haversine", 4, haversine_distance)
    return conn


def _column_exists(cursor: sqlite3.Cursor, table: str, column: str) -> bool:
    cursor.execute(f"PRAGMA table_info({table});")
    return any(row["name"] == column for row in cursor.fetchall())


def init_db():
    conn = get_db()
    cursor = conn.cursor()

    # Improve concurrent read/write safety
    cursor.execute("PRAGMA journal_mode = WAL;")

    # --- Users ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            display_name TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user' CHECK (role IN ('user', 'admin')),
            is_active INTEGER NOT NULL DEFAULT 1,
            is_verified INTEGER NOT NULL DEFAULT 0,
            failed_attempts INTEGER NOT NULL DEFAULT 0,
            locked_until TEXT,
            created_at TEXT NOT NULL,
            last_login_at TEXT
        )
    """)

    if not _column_exists(cursor, "users", "is_verified"):
        cursor.execute("ALTER TABLE users ADD COLUMN is_verified INTEGER NOT NULL DEFAULT 0;")

    # --- Server-side Sessions (only SHA-256 hash of token is stored) ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            token_hash TEXT NOT NULL UNIQUE,
            csrf_token TEXT NOT NULL,
            ip_address TEXT,
            user_agent TEXT,
            created_at TEXT NOT NULL,
            last_seen_at TEXT NOT NULL,
            expires_at TEXT NOT NULL,
            revoked_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    # --- Events ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            description TEXT,
            category TEXT NOT NULL,
            emoji TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            location_name TEXT NOT NULL,
            starts_at TEXT NOT NULL,
            ends_at TEXT NOT NULL,
            attendees INTEGER DEFAULT 1,
            creator_name TEXT DEFAULT 'Local Neighbor',
            creator_id TEXT,
            tags TEXT DEFAULT '',
            is_demo INTEGER NOT NULL DEFAULT 0,
            is_hidden INTEGER NOT NULL DEFAULT 0,
            hidden_reason TEXT,
            checkin_count INTEGER NOT NULL DEFAULT 0,
            report_count INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            FOREIGN KEY (creator_id) REFERENCES users(id) ON DELETE SET NULL
        )
    """)

    # Safe migrations for existing databases
    if not _column_exists(cursor, "events", "creator_id"):
        cursor.execute("ALTER TABLE events ADD COLUMN creator_id TEXT;")
    if not _column_exists(cursor, "events", "is_demo"):
        cursor.execute("ALTER TABLE events ADD COLUMN is_demo INTEGER NOT NULL DEFAULT 0;")
        # Label previously seeded events (no creator_id) as demo samples
        cursor.execute("UPDATE events SET is_demo = 1 WHERE creator_id IS NULL;")
    if not _column_exists(cursor, "events", "is_hidden"):
        cursor.execute("ALTER TABLE events ADD COLUMN is_hidden INTEGER NOT NULL DEFAULT 0;")
    if not _column_exists(cursor, "events", "hidden_reason"):
        cursor.execute("ALTER TABLE events ADD COLUMN hidden_reason TEXT;")
    if not _column_exists(cursor, "events", "checkin_count"):
        cursor.execute("ALTER TABLE events ADD COLUMN checkin_count INTEGER NOT NULL DEFAULT 0;")
    if not _column_exists(cursor, "events", "report_count"):
        cursor.execute("ALTER TABLE events ADD COLUMN report_count INTEGER NOT NULL DEFAULT 0;")

    # --- Server-side RSVPs (unique per user + event) ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rsvps (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id TEXT NOT NULL,
            user_id TEXT NOT NULL,
            created_at TEXT NOT NULL,
            UNIQUE(event_id, user_id),
            FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    # --- On-Site GPS Check-ins (hard proof an activity is real) ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS checkins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id TEXT NOT NULL,
            user_id TEXT NOT NULL,
            user_lat REAL NOT NULL,
            user_lng REAL NOT NULL,
            distance_m INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            UNIQUE(event_id, user_id),
            FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    # --- Community Fake/Spam Reports (auto-hide after threshold) ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id TEXT NOT NULL,
            user_id TEXT NOT NULL,
            reason TEXT NOT NULL,
            details TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            UNIQUE(event_id, user_id),
            FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    # --- Auth Audit Log (email stored as SHA-256 prefix for privacy) ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS auth_audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT NOT NULL,
            user_id TEXT,
            email_hash TEXT,
            ip_address TEXT,
            user_agent TEXT,
            detail TEXT,
            created_at TEXT NOT NULL
        )
    """)

    # Indexes
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_lat_lng ON events(latitude, longitude);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_category ON events(category);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_creator ON events(creator_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_sessions_expires ON sessions(expires_at);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_rsvps_user ON rsvps(user_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_checkins_event ON checkins(event_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_reports_event ON reports(event_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_hidden ON events(is_hidden);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_audit_user ON auth_audit_log(user_id);")

    conn.commit()
    conn.close()
