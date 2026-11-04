# 🛰️ NearNow — What's Happening Around Me?

> A location-based discovery system showing temporary, spontaneous, and local activities rather than permanent businesses.

---

## 🌟 Overview

Unlike Google Maps, Yelp, or TripAdvisor—which focus on permanent commercial establishments (restaurants, retail stores, banks)—**NearNow** is dedicated entirely to **ephemeral, temporary, and hyper-local happenings**:

- 🎸 **Live music & street busking**
- ⚽ **Football matches & casual pickup games**
- 🛍️ **Local flea markets & vintage pop-ups**
- 🎨 **Art exhibitions & open-air showcases**
- 🎓 **Campus fests & student demos**
- 🍜 **Food festivals & pop-up food trucks**
- 🤝 **Community gatherings & neighborhood meetups**

Users can immediately see what is happening within a customizable radius (e.g., **500m, 1 km, 2 km, 5 km, 10 km**) from their real-time GPS coordinates, view countdowns for active events, drop pins to post new pop-up activities, and RSVP to crowdsource attendance.

---

## 🚀 Quick Start

### 1. Requirements
- Python 3.10+ (Tested with Python 3.14)
- A modern web browser (Chrome, Edge, Firefox, Safari)

### 2. Run the Application
Open a terminal in the project directory (`C:\Users\Rahul\.gemini\antigravity\scratch\nearnow`) and run:

```powershell
python run.py
```

This will automatically:
1. Initialize the SQLite database (`data/nearnow.db`).
2. Start the FastAPI server on `http://127.0.0.1:8000`.
3. Open your browser automatically to `http://localhost:8000`.
4. Provide interactive Swagger API documentation at `http://localhost:8000/docs`.

---

## 🛠️ Architecture & Tech Stack

```
nearnow/
├── backend/
│   ├── app.py          # FastAPI REST endpoints & spatial queries
│   ├── database.py     # SQLite connection & Haversine distance function
│   ├── models.py       # Pydantic schemas
│   ├── seeder.py       # Local demo activity generator
│   └── __init__.py
├── static/
│   ├── index.html      # Responsive Single-Page Application UI
│   ├── styles.css      # Dark glassmorphism styling & Leaflet map markers
│   └── app.js          # Leaflet map, GPS tracking & state controller
├── run.py              # Single-command launcher
├── requirements.txt    # Project dependencies (fastapi, uvicorn)
└── README.md           # Documentation
```

### Key Technical Highlights:
1. **Haversine Geospatial Queries in SQLite**:
   - Uses Earth radius $R = 6371\text{ km}$ and spherical trigonometry to compute exact distances in kilometers between user GPS and event coordinates:
     $$d = 2R \arcsin\left(\sqrt{\sin^2\left(\frac{\Delta\phi}{2}\right) + \cos(\phi_1)\cos(\phi_2)\sin^2\left(\frac{\Delta\lambda}{2}\right)}\right)$$
   - Registered directly inside SQLite via Python `conn.create_function("haversine", 4, haversine_distance)`, allowing ultra-fast filtering:
     `SELECT *, haversine(...) AS distance_km FROM events WHERE distance_km <= :radius ORDER BY distance_km ASC`.
2. **Zero External API Keys**:
   - Interactive map powered by **Leaflet.js** and high-contrast **CartoDB Voyager** vector tiles. No billing setup or Google Maps API key required.
3. **Synchronized Map & Feed**:
   - Hovering or clicking an event card smoothly animates the map pin and opens its popup.
   - Clicking a pin on the map highlights and smoothly scrolls to the card in the list.
4. **Time Status & Ephemerality Engine**:
   - 🟢 **Ongoing Now** with live countdowns (e.g. `Ends in 45m`)
   - 🟡 **Starting Soon** (within next 2 hours)
   - ⚪ **Later Today / Tonight**
   - 📅 **Upcoming / Tomorrow**
5. **Interactive Pin-Dropping & Seeding**:
   - Click "+ Post Activity" to publish events with custom durations, spot names, and categories.
   - Click "✨ Seed Nearby" to dynamically generate realistic activities around any location you explore!

---

## 📡 REST API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/events` | Query nearby events by `lat`, `lng`, `radius_km`, `category`, `time_filter` |
| `POST` | `/api/events` | Create a new temporary event |
| `POST` | `/api/events/{id}/attend` | RSVP / increment attendee counter |
| `POST` | `/api/events/seed` | Dynamically generate sample events around given coordinates |
| `GET` | `/api/categories` | Retrieve supported activity categories & emojis |
| `GET` | `/docs` | Interactive OpenAPI / Swagger UI |

---

## 📱 Features Walkthrough

1. **Auto GPS Geolocation**: On opening, the browser detects your location and centers the map with a glowing pulse beacon.
2. **Radius Adjustment**: Use the top-bar dropdown to switch between 1 km, 2 km, 5 km, 10 km, or 25 km. The radius circle on the map expands and contracts in real time.
3. **Category Chips**: Quickly filter the feed to 🎸 Live Music, ⚽ Football/Sports, 🛍️ Markets, 🎨 Exhibitions, 🎓 Campus events, 🍜 Food fests, or 🤝 Community meetups.
4. **Map Repositioning**: Click anywhere on the map or select a preset city from the top dropdown to explore temporary activities in other neighborhoods!
