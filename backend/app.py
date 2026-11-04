import os
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, List

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .database import get_db, init_db
from .models import EventCreate, EventResponse, SeedRequest, RSVPResponse
from .seeder import seed_events_around, seed_all_bangalore_areas

app = FastAPI(
    title="NearNow API",
    description="Location-based discovery system for temporary and local activities around you.",
    version="1.0.0"
)

# Enable CORS for flexible development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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
    "other": "📍"
}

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

@app.get("/api/events")
def get_events(
    lat: float = Query(..., description="User latitude"),
    lng: float = Query(..., description="User longitude"),
    radius_km: float = Query(5.0, ge=0.1, le=50.0, description="Discovery radius in kilometers"),
    category: Optional[str] = Query("all", description="Category filter"),
    time_filter: Optional[str] = Query("all", description="all, now, today, upcoming"),
    search: Optional[str] = Query(None, description="Optional text search")
):
    conn = get_db()
    cursor = conn.cursor()

    query = """
        SELECT *, haversine(latitude, longitude, ?, ?) AS distance_km
        FROM events
        WHERE haversine(latitude, longitude, ?, ?) <= ?
    """
    params = [lat, lng, lat, lng, radius_km]

    if category and category != "all":
        query += " AND category = ?"
        params.append(category)

    if search:
        query += " AND (title LIKE ? OR description LIKE ? OR location_name LIKE ?)"
        term = f"%{search}%"
        params.extend([term, term, term])

    query += " ORDER BY distance_km ASC"

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    events = []
    now = datetime.now()

    for row in rows:
        d = dict(row)
        status, time_badge = compute_event_status(d["starts_at"], d["ends_at"])
        
        # Apply time filtering
        if time_filter == "now" and status != "ongoing":
            continue
        elif time_filter == "today":
            try:
                st = datetime.fromisoformat(d["starts_at"])
                if st.date() != now.date() and status != "ongoing":
                    continue
            except Exception:
                pass
        elif time_filter == "ended_hidden" and status == "ended":
            continue

        d["status"] = status
        d["time_badge"] = time_badge
        d["distance_km"] = round(d["distance_km"], 2)
        events.append(d)

    # Prioritize active & upcoming events first, sorted by proximity
    status_priority = {"ongoing": 0, "starting_soon": 1, "later_today": 2, "tomorrow": 3, "upcoming": 4, "ended": 5}
    events.sort(key=lambda e: (status_priority.get(e["status"], 3), e["distance_km"]))

    return {
        "count": len(events),
        "radius_km": radius_km,
        "center": {"lat": lat, "lng": lng},
        "events": events
    }

@app.post("/api/events", response_model=EventResponse)
def create_event(event_in: EventCreate):
    conn = get_db()
    cursor = conn.cursor()
    
    event_id = f"evt_{uuid.uuid4().hex[:8]}"
    emoji = event_in.emoji or CATEGORY_EMOJIS.get(event_in.category, "📍")
    now_str = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

    cursor.execute("""
        INSERT INTO events 
        (id, title, description, category, emoji, latitude, longitude, location_name, starts_at, ends_at, attendees, creator_name, tags, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?, ?)
    """, (
        event_id,
        event_in.title.strip(),
        (event_in.description or "").strip(),
        event_in.category,
        emoji,
        event_in.latitude,
        event_in.longitude,
        event_in.location_name.strip(),
        event_in.starts_at,
        event_in.ends_at,
        event_in.creator_name or "Local Neighbor",
        event_in.tags or f"#{event_in.category}",
        now_str
    ))
    conn.commit()
    conn.close()

    status, time_badge = compute_event_status(event_in.starts_at, event_in.ends_at)

    return EventResponse(
        id=event_id,
        title=event_in.title,
        description=event_in.description,
        category=event_in.category,
        emoji=emoji,
        latitude=event_in.latitude,
        longitude=event_in.longitude,
        location_name=event_in.location_name,
        starts_at=event_in.starts_at,
        ends_at=event_in.ends_at,
        attendees=1,
        creator_name=event_in.creator_name,
        tags=event_in.tags,
        created_at=now_str,
        distance_km=0.0,
        status=status,
        time_badge=time_badge
    )

@app.post("/api/events/{event_id}/attend", response_model=RSVPResponse)
def attend_event(event_id: str):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE events SET attendees = attendees + 1 WHERE id = ?", (event_id,))
    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Event not found")
    
    cursor.execute("SELECT attendees FROM events WHERE id = ?", (event_id,))
    new_count = cursor.fetchone()["attendees"]
    conn.commit()
    conn.close()

    return RSVPResponse(
        event_id=event_id,
        attendees=new_count,
        message="You're marked as attending! See you there."
    )

@app.post("/api/events/seed")
def seed_events(req: SeedRequest):
    count = min(max(req.count or 8, 3), 20)
    created = seed_events_around(req.latitude, req.longitude, count=count)
    return {
        "status": "success",
        "message": f"Generated {len(created)} temporary activities around coordinates ({req.latitude:.4f}, {req.longitude:.4f})",
        "events": created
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
        {"id": "community", "name": "Community & Meetups", "emoji": "🤝"}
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

@app.get("/")
def serve_index():
    index_file = STATIC_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file, headers={"Cache-Control": "no-cache, no-store, must-revalidate"})
    return {"message": "NearNow API running. Create static/index.html to view UI."}
