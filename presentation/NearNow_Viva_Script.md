# NearNow — Software Engineering Project Presentation
## Complete 25-Slide Viva & Demonstration Script

**Project Title:** NearNow — What's Happening Around Me? (Bengaluru Edition)  
**Repository:** https://github.com/Rahulcrathod/nearnow  
**Live Local URL:** `http://127.0.0.1:8001` | **API Docs:** `http://127.0.0.1:8001/docs`  
**Total Recommended Speaking Time:** ~12–15 minutes (~30–40 seconds per slide)

---

### Slide 1 — Title Slide (~25 sec)
"Good morning/afternoon everyone. Today I am presenting my Software Engineering project titled **NearNow — What's Happening Around Me? (Bengaluru Edition)**, a location-based web platform designed specifically for discovering temporary, spontaneous, and hyper-local activities rather than permanent businesses." *(Read your Name, USN, Department/College, and Guide Name from the slide.)*

### Slide 2 — Introduction (~35 sec)
"Urban neighborhoods host vibrant temporary activities every day—acoustic busking, pickup turf football, weekend flea markets, art showcases, college fests, and food pop-ups. However, existing maps are built around permanent commercial venues. NearNow shifts the focus from *permanent places* to *ephemeral happenings* using an interactive map, distance-based discovery, and live countdown timers—pre-populated for eight major Bengaluru hubs."

### Slide 3 — Problem Statement (~35 sec)
"People often miss local activities happening just 1 to 2 kilometers away because information is scattered across WhatsApp groups, Instagram stories, and campus notice boards. Static maps ignore time-bounded events, while commercial ticketing platforms focus on paid, large-scale venues. Therefore, we need a lightweight, real-time, open-source platform that answers two questions simultaneously: *what is near me* and *is it happening right now?*"

### Slide 4 — Objectives (~30 sec)
"Our primary objective is to build a full-stack location-based discovery system for temporary local activities with real-time proximity sorting and lifecycle status tracking. Secondary objectives include zero-API-key interactive mapping via OpenStreetMap, quick radius/category/time/keyword filtering, crowdsourced event publishing with validation, atomic RSVP tracking, and multi-platform deployment readiness."

### Slide 5 — Existing System (~30 sec)
"Today, users rely on three fragmented channels: commercial maps like Google Maps and Yelp for permanent businesses, social media posts that expire or lack geographic indexing, and ticketing apps tailored to large paid events. This creates poor spatial accuracy, no unified countdown view, high API billing for developers, and high friction for small community organizers."

### Slide 6 — Proposed System (~35 sec)
"NearNow solves this with a single unified dashboard built around three pillars: spatial awareness using the Haversine formula inside SQLite, temporal awareness computing live badges like `Ends in 1h 18m` or `Starts in 20m`, and frictionless crowdsourcing through a pin-drop modal and one-click RSVP. It uses Leaflet with free OpenStreetMap tiles—zero API keys, zero billing."

### Slide 7 — System Requirements (~30 sec)
"Functionally, the system supports radius-based discovery from 1 to 10 km (API accepts 0.1–50 km), switching between 8 Bengaluru hubs or live GPS, category/time/keyword filtering, event creation, RSVP increment, and demo seeding. Non-functionally, we measured localhost API responses under 20 ms, ensured XSS escaping and parameterized SQL, and kept the app lightweight to run on any standard dual-core machine with Python 3.10+."

### Slide 8 — Technology Stack (~30 sec)
"The backend uses **Python 3.14**, **FastAPI 0.141.1**, **Uvicorn 0.53.0**, and **Pydantic 2.13.5** backed by **SQLite 3**. The frontend is a responsive single-page application using **HTML5**, **Vanilla ES6+ JavaScript**, **CSS3 glassmorphism**, **Tailwind CSS CDN**, and **Google Fonts (Plus Jakarta Sans)**. Mapping uses **Leaflet.js 1.9.4** bundled locally inside `static/vendor/` with **OpenStreetMap** raster tiles."

### Slide 9 — System Architecture Diagram (~45 sec)
"This diagram shows our 3-tier client-server architecture. On the left, the Browser Layer handles DOM events, `localStorage` for RSVP deduplication, and on-demand HTML5 Geolocation. Next, the Frontend SPA Layer contains `index.html`, `styles.css`, the `app.js` controller, and the locally bundled Leaflet map engine. It communicates over HTTP REST/JSON with our FastAPI Backend running on Uvicorn. FastAPI validates payloads using Pydantic, runs lifecycle logic, and registers our custom `haversine` SQL function inside SQLite `data/nearnow.db`. Externally, only map tiles and styling CDNs are fetched."

### Slide 10 — UML Use Case Diagram (~40 sec)
"Here we have two primary human actors—**Local Explorer** and **Event Organizer** (which inherits Explorer capabilities)—plus external system actors: **Browser GPS**, **OpenStreetMap**, and **Developer/Reviewer**. Notice `Discover Nearby Activities` *includes* Haversine calculation and status badge computation, while keyword search and demo seeding *extend* discovery conditionally. Publishing *includes* Pydantic payload validation. We intentionally kept the MVP authentication-free, so there is no login or admin actor."

### Slide 11 — UML Activity Diagram (~40 sec)
"The swimlane activity diagram traces our workflow across User, Frontend SPA, FastAPI Backend, and SQLite. On load, the SPA initializes Indiranagar, queries `/api/events`, runs Haversine filtering, computes status badges, and renders synchronized pins and cards. From there, three branches exist: re-filtering loops back to the query; publishing opens the modal, validates via Pydantic (returning 422 on invalid input or inserting on valid input); and RSVP checks `localStorage` before executing an atomic `attendees + 1` update."

### Slide 12 — Data Flow Diagrams (DFD Level 0 & 1) (~40 sec)
"The Level 0 Context Diagram treats NearNow as a single process `0.0` exchanging spatial queries, event payloads, GPS coordinates, and raster map tiles with four external entities. Level 1 decomposes this into six concrete processes: `1.0 Manage Location & Map`, `2.0 Query & Filter Events`, `3.0 Compute Status & Rank`, `4.0 Validate & Publish Event`, `5.0 Process RSVP Attendance`, and `6.0 Generate Demo Seed Data`, interacting with data stores `D1: events (SQLite)` and `D2: nearnow_attending (localStorage)`."

### Slide 13 — UML Sequence Diagram (~40 sec)
"This sequence diagram covers three core interactions across six lifelines: User, Browser SPA, Leaflet Map, FastAPI, SQLite, and OSM Tile Server. Phase A shows discovery from hub selection through `flyTo()`, tile fetching, and `GET /api/events` Haversine sorting. Phase B shows event publishing with an `alt` fragment distinguishing valid inserts from 422 validation errors. Phase C shows RSVP atomic updates returning the incremented attendee count."

### Slide 14 — Database Design & ER Diagram (~40 sec)
"On the left is our **actual implemented physical schema**—a single denormalized `events` table in SQLite with 14 columns, primary key `id`, and two secondary B-tree indexes on `(latitude, longitude)` and `(category)`. There are no foreign keys in the MVP, enabling zero-join reads. On the right, clearly marked as *Proposed Future v2*, is a normalized relational design introducing `USERS`, `CATEGORIES`, and a `RSVPS` join table for multi-user authentication and server-side deduplication."

### Slide 15 — Module Description (~35 sec)
"Our codebase is cleanly separated into six cohesive modules: `database.py` (SQLite connection, schema, Haversine UDF), `models.py` (Pydantic validation schemas), `seeder.py` (8 Bengaluru hubs and 7 category templates), `app.py` (FastAPI REST routes, CORS, status computation), `static/app.js` + `index.html` + `styles.css` (SPA controller, map sync, UI), and `run.py` (Windows-safe launcher with automatic port detection)."

### Slide 16 — Application Workflow Flowchart (~35 sec)
"Walking through execution end-to-end: Phase 1 boots `run.py`, scans ports 8000–8014, initializes SQLite and the Haversine UDF, seeds 48 Bengaluru events if under 45 rows exist, and launches the browser. Phase 2 initializes Leaflet at Indiranagar with a 2 km circle, fetches OSM tiles, queries `/api/events`, and renders ranked cards and pins. Phase 3 handles four interactive user paths—filtering, bi-directional map sync, pop-up creation, and RSVP—all looping back cleanly."

### Slide 17 — Live Dashboard Screenshot (~35 sec)
"Here is a genuine screenshot of the running NearNow application at `http://127.0.0.1:8001`. It defaults immediately to **Indiranagar (100ft / 12th Main)** with a dashed 2 km radius ring over real OpenStreetMap tiles. Six active activities appear on the left, sorted by status and proximity—for example, *Rooftop Sunset Jazz & Saxophone* at `1.14 km away` with a live green pulsing badge `Ends in 1h 18m` and `26 going`."

### Slide 18 — Map Popup & Create Modal Screenshots (~35 sec)
"These two live screenshots demonstrate core user interactions. On the left, clicking an event card smoothly flies the map to its pin and opens a custom glassmorphism popup with live countdown, distance, landmark, attendee count, and `+1 I'm Going` button. On the right, clicking `+ Post Pop-up` opens the high-z-index creation modal featuring 8 category tiles, landmark input, timing presets, locked pin coordinates, and instant publishing. Note that there is intentionally no login/admin panel in this MVP."

### Slide 19 — API Documentation (Swagger UI) (~30 sec)
"Because NearNow is built with FastAPI, it automatically exposes interactive OpenAPI 3.1 documentation at `/docs`. Reviewers and frontend developers can inspect all 8 registered routes and 6 Pydantic schemas—including `GET /api/events`, `POST /api/events`, `POST /api/events/{event_id}/attend`, `POST /api/events/seed`, and `GET /api/categories`—and execute live test requests directly from the browser."

### Slide 20 — Implementation Details (~40 sec)
"Key engineering highlights include: registering Python's `haversine_distance()` function directly into SQLite using `conn.create_function()` with Earth radius `R = 6371 km`; a deterministic lifecycle state engine (`ongoing`, `starting_soon`, `later_today`, `tomorrow`, `upcoming`, `ended`) used for both UI badges and priority sorting; parameterized SQL queries preventing SQL injection; `escapeHtml()` XSS protection; and local vendoring of Leaflet 1.9.4 so CDN outages never break the map."

### Slide 21 — Testing (~35 sec)
"We executed 5 automated unit and integration tests in `tests/test_backend.py` using Python's `unittest` and FastAPI `TestClient`—all 5 passed in **0.240 seconds**. These verify Haversine distance accuracy, seeding and radius querying, event creation plus atomic RSVP increment, category listing, and SPA root serving. Separately on the right, we clearly list *proposed* tests—such as load testing, Playwright E2E tests, negative validation checks, and security penetration tests—that are not yet executed."

### Slide 22 — Results & Discussion (~35 sec)
"All core MVP objectives were delivered and demonstrated live. We benchmarked 5 sequential localhost requests per endpoint against our 49-event SQLite database: `GET /api/events` averaged **5.48 ms** at 2 km, **5.62 ms** at 5 km, and **7.88 ms** at 10 km (42 events returned). `GET /api/categories` averaged **3.39 ms** and `/docs` **1.84 ms**. Note that these measure loopback API latency and exclude external OSM tile transfer times."

### Slide 23 — Advantages & Limitations (~30 sec)
"Key advantages include hyper-local ephemeral focus, zero external map API billing, sub-10 ms local spatial queries, offline-safe Leaflet assets, and container-ready deployment files (`Dockerfile`, `render.yaml`, `netlify.toml`). Honest current limitations include no user authentication/moderation, permissive development CORS (`*`), client-side-only RSVP deduplication, single-table SQLite linear distance scan, and no automatic cleanup job for expired rows."

### Slide 24 — Future Enhancements (~30 sec)
"Looking ahead, we plan to migrate from SQLite to **PostgreSQL with PostGIS** GiST spatial indexes for city-scale performance, add **JWT/OAuth authentication** with organizer edit/delete permissions and an admin moderation dashboard, implement server-side `RSVPS` deduplication and rate limiting, restrict CORS origins, add WebSocket live updates and push alerts, and build a PWA/mobile companion app."

### Slide 25 — Conclusion & Thank You (~25 sec)
"In conclusion, NearNow demonstrates how combining spherical geospatial math, temporal lifecycle tracking, clean FastAPI microservices, and open-source Leaflet mapping delivers a practical, zero-cost solution for discovering spontaneous local life. The source code is live on GitHub at `Rahulcrathod/nearnow`. Thank you for your time and attention—I am happy to answer any questions!"

---

## 🎯 Quick Viva Examiner Q&A Prep

1. **Q: Why SQLite + Python Haversine instead of Google Maps API or PostGIS?**  
   *A:* For an academic MVP with tens to thousands of city events, embedding `haversine()` as a SQLite UDF keeps setup zero-config, portable (one `.db` file), and sub-10 ms while avoiding external billing. For millions of records, PostGIS with GiST R-tree indexing is our proposed upgrade path.
2. **Q: Why does the Haversine formula work better than Euclidean distance?**  
   *A:* Earth is a sphere, not a flat plane. Degrees of longitude shrink by `cos(latitude)` as you move away from the equator. Haversine computes exact great-circle surface distance using spherical trigonometry (`R = 6371 km`).
3. **Q: How do you prevent SQL injection and XSS?**  
   *A:* All SQL queries use `?` parameterized bindings (never f-strings for user inputs). On the frontend, all dynamic strings rendered via template literals pass through `escapeHtml()` to escape `<`, `>`, `&`, `"`, and `'`.
4. **Q: Why is there no login or admin panel?**  
   *A:* NearNow prioritizes frictionless open discovery and fast MVP validation. We documented auth, RBAC, moderation, and server-side RSVP uniqueness as limitations and designed the normalized v2 ER schema in Slide 14 for future rollout.
5. **Q: What happens if a user denies GPS permission?**  
   *A:* The app gracefully notifies the user via toast and remains centered on Indiranagar, Bengaluru (`12.9784, 77.6408`). Users can also click anywhere on the map or pick any of the 8 preset Bengaluru hubs.
