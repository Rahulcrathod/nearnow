"""
Generate high-resolution (2400x1260 / 2x crisp) Software Engineering diagrams
for NearNow using clean SVG + headless Chrome rendering.
"""
import os
import subprocess
import pathlib

OUT_DIR = pathlib.Path(r"C:\Users\Rahul\.gemini\antigravity\scratch\nearnow\presentation\diagrams")
HTML_DIR = OUT_DIR / "_html"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PROFILE = os.path.join(os.environ.get("TEMP", r"C:\Temp"), "chrome_diag_prof")

OUT_DIR.mkdir(parents=True, exist_ok=True)
HTML_DIR.mkdir(parents=True, exist_ok=True)
pathlib.Path(PROFILE).mkdir(parents=True, exist_ok=True)

COMMON_DEFS = """
<defs>
  <style>
    text { font-family: 'Segoe UI', Arial, sans-serif; }
    .mono { font-family: 'Consolas', 'Courier New', monospace; }
    .title { font-size: 26px; font-weight: 800; fill: #0F172A; }
    .subtitle { font-size: 14px; font-weight: 500; fill: #475569; }
    .layer-title { font-size: 13px; font-weight: 800; letter-spacing: 0.8px; text-transform: uppercase; }
    .box-title { font-size: 14px; font-weight: 700; }
    .box-sub { font-size: 11.5px; }
    .label { font-size: 11px; font-weight: 600; }
    .small { font-size: 10.5px; }
    .badge { font-size: 10px; font-weight: 700; }
    .flow-label { font-size: 10.5px; font-weight: 700; fill: #1D4ED8; }
    .ret-label { font-size: 10.5px; font-weight: 600; fill: #0F766E; }
    text:not([fill]) { fill: #0F172A; }
    .small:not([fill]), .box-sub:not([fill]) { fill: #334155; }
  </style>
  <filter id="shadow" x="-6%" y="-6%" width="114%" height="118%">
    <feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#0F172A" flood-opacity="0.10"/>
  </filter>
  <marker id="arr-blue" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M0,1 L10,5 L0,9 z" fill="#2563EB"/>
  </marker>
  <marker id="arr-navy" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M0,1 L10,5 L0,9 z" fill="#0F172A"/>
  </marker>
  <marker id="arr-teal" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M0,1 L10,5 L0,9 z" fill="#0D9488"/>
  </marker>
  <marker id="arr-amber" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M0,1 L10,5 L0,9 z" fill="#D97706"/>
  </marker>
  <marker id="arr-purple" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M0,1 L10,5 L0,9 z" fill="#7C3AED"/>
  </marker>
  <marker id="arr-red" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M0,1 L10,5 L0,9 z" fill="#DC2626"/>
  </marker>
  <marker id="arr-open" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
    <path d="M1,1 L9,5 L1,9" fill="none" stroke="#334155" stroke-width="1.6"/>
  </marker>
</defs>
"""

def wrap_html(svg_body: str, w: int = 1600, h: int = 860, bg: str = "#FFFFFF") -> str:
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  html, body {{ width:{w}px; height:{h}px; overflow:hidden; background:{bg}; }}
  svg {{ display:block; width:{w}px; height:{h}px; }}
</style>
</head>
<body>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <rect x="0" y="0" width="{w}" height="{h}" fill="{bg}"/>
  {COMMON_DEFS}
  {svg_body}
</svg>
</body>
</html>"""


# =====================================================================
# 1. SYSTEM ARCHITECTURE DIAGRAM (1600x860)
# =====================================================================
def diagram_architecture():
    s = """
  <!-- Subtle header bar -->
  <text x="40" y="42" class="title">NearNow — 3-Tier System Architecture</text>
  <text x="40" y="64" class="subtitle">Client-Server SPA Architecture with Embedded Geospatial SQLite Engine &amp; Open External Services</text>

  <!-- Layer 1: Client / User Layer -->
  <rect x="30" y="90" width="235" height="720" rx="14" fill="#F1F5F9" stroke="#CBD5E1" stroke-width="1.8"/>
  <rect x="30" y="90" width="235" height="36" rx="14" fill="#0F172A"/>
  <rect x="30" y="112" width="235" height="14" fill="#0F172A"/>
  <text x="147" y="113" text-anchor="middle" class="layer-title" fill="#FFFFFF">CLIENT / USER LAYER</text>

  <g filter="url(#shadow)">
    <rect x="52" y="160" width="191" height="140" rx="10" fill="#FFFFFF" stroke="#2563EB" stroke-width="2"/>
    <circle cx="147" cy="195" r="18" fill="#DBEAFE"/>
    <circle cx="147" cy="190" r="6" fill="#1D4ED8"/>
    <path d="M135,207 C135,199 159,199 159,207" fill="#1D4ED8"/>
    <text x="147" y="232" text-anchor="middle" class="box-title">Web / Mobile Browser</text>
    <text x="147" y="252" text-anchor="middle" class="box-sub">Chrome, Edge, Firefox, Safari</text>
    <text x="147" y="270" text-anchor="middle" class="small">Responsive 16:9 / Mobile UI</text>
    <text x="147" y="286" text-anchor="middle" class="small mono">http://127.0.0.1:8001</text>
  </g>

  <g filter="url(#shadow)">
    <rect x="52" y="345" width="191" height="130" rx="10" fill="#FFFFFF" stroke="#0D9488" stroke-width="2"/>
    <rect x="92" y="362" width="110" height="22" rx="11" fill="#CCFBF1"/>
    <text x="147" y="377" text-anchor="middle" class="badge" fill="#0F766E">BROWSER STORAGE</text>
    <text x="147" y="405" text-anchor="middle" class="box-title">localStorage</text>
    <text x="147" y="426" text-anchor="middle" class="small mono">nearnow_attending</text>
    <text x="147" y="446" text-anchor="middle" class="small">Stores RSVP event IDs</text>
    <text x="147" y="462" text-anchor="middle" class="small">prevents duplicate clicks</text>
  </g>

  <g filter="url(#shadow)">
    <rect x="52" y="520" width="191" height="130" rx="10" fill="#FFFFFF" stroke="#7C3AED" stroke-width="2"/>
    <rect x="85" y="537" width="124" height="22" rx="11" fill="#EDE9FE"/>
    <text x="147" y="552" text-anchor="middle" class="badge" fill="#6D28D9">DEVICE / HARDWARE</text>
    <text x="147" y="580" text-anchor="middle" class="box-title">HTML5 Geolocation</text>
    <text x="147" y="601" text-anchor="middle" class="small mono">navigator.geolocation</text>
    <text x="147" y="620" text-anchor="middle" class="small">On-demand GPS coords</text>
    <text x="147" y="636" text-anchor="middle" class="small">(Indiranagar fallback)</text>
  </g>

  <!-- Layer 2: Presentation / Frontend SPA Layer -->
  <rect x="305" y="90" width="315" height="720" rx="14" fill="#EFF6FF" stroke="#93C5FD" stroke-width="1.8"/>
  <rect x="305" y="90" width="315" height="36" rx="14" fill="#1E40AF"/>
  <rect x="305" y="112" width="315" height="14" fill="#1E40AF"/>
  <text x="462" y="113" text-anchor="middle" class="layer-title" fill="#FFFFFF">FRONTEND SPA LAYER (static/)</text>

  <g filter="url(#shadow)">
    <rect x="328" y="150" width="269" height="110" rx="10" fill="#FFFFFF" stroke="#3B82F6" stroke-width="1.8"/>
    <text x="462" y="177" text-anchor="middle" class="box-title">UI View (index.html + styles.css)</text>
    <text x="462" y="198" text-anchor="middle" class="box-sub">Header • Area Switcher • Radius Pills</text>
    <text x="462" y="216" text-anchor="middle" class="box-sub">Category Chips • Time &amp; Search Filter</text>
    <text x="462" y="234" text-anchor="middle" class="small">Dark Glassmorphism • Post Pop-up Modal • Toasts</text>
  </g>

  <g filter="url(#shadow)">
    <rect x="328" y="285" width="269" height="165" rx="10" fill="#FFFFFF" stroke="#2563EB" stroke-width="2"/>
    <text x="462" y="313" text-anchor="middle" class="box-title">SPA Controller (app.js)</text>
    <text x="346" y="337" class="box-sub">• Central state (lat, lng, radius, filters)</text>
    <text x="346" y="357" class="box-sub">• BANGALORE_HUBS (8 preset hubs)</text>
    <text x="346" y="377" class="box-sub">• Bi-directional Map ↔ Feed sync</text>
    <text x="346" y="397" class="box-sub">• Debounced search (200 ms) + Fetch API</text>
    <text x="346" y="417" class="box-sub">• XSS sanitization via <tspan class="mono">escapeHtml()</tspan></text>
    <text x="346" y="437" class="small mono" fill="#2563EB">NEARNOW_API_BASE (Netlify proxy ready)</text>
  </g>

  <g filter="url(#shadow)">
    <rect x="328" y="475" width="269" height="145" rx="10" fill="#FFFFFF" stroke="#0284C7" stroke-width="2"/>
    <text x="462" y="503" text-anchor="middle" class="box-title">Map Engine (Leaflet.js 1.9.4)</text>
    <text x="346" y="527" class="box-sub">• Bundled locally (<tspan class="mono">static/vendor/</tspan>)</text>
    <text x="346" y="547" class="box-sub">• Pulsing Discovery Center marker</text>
    <text x="346" y="567" class="box-sub">• Dynamic radius ring (<tspan class="mono">L.circle</tspan>)</text>
    <text x="346" y="587" class="box-sub">• Category-colored emoji pin markers</text>
    <text x="346" y="607" class="box-sub">• Smooth <tspan class="mono">flyTo()</tspan> &amp; click-to-recenter</text>
  </g>

  <g filter="url(#shadow)">
    <rect x="328" y="645" width="269" height="140" rx="10" fill="#F8FAFC" stroke="#64748B" stroke-width="1.6" stroke-dasharray="5,3"/>
    <text x="462" y="672" text-anchor="middle" class="box-title">Deployment Edge (Optional)</text>
    <text x="462" y="695" text-anchor="middle" class="box-sub">netlify.toml — Static CDN Publish</text>
    <text x="462" y="715" text-anchor="middle" class="small mono">/api/* → Render / Railway Backend</text>
    <text x="462" y="736" text-anchor="middle" class="small">Zero-CORS Reverse Proxy (status 200)</text>
    <text x="462" y="756" text-anchor="middle" class="small">HTTPS enables Browser GPS in Prod</text>
  </g>

  <!-- Layer 3: Backend / Application Layer -->
  <rect x="680" y="90" width="385" height="720" rx="14" fill="#F0FDF4" stroke="#86EFAC" stroke-width="1.8"/>
  <rect x="680" y="90" width="385" height="36" rx="14" fill="#0F766E"/>
  <rect x="680" y="112" width="385" height="14" fill="#0F766E"/>
  <text x="872" y="113" text-anchor="middle" class="layer-title" fill="#FFFFFF">BACKEND / APPLICATION LAYER (backend/)</text>

  <g filter="url(#shadow)">
    <rect x="703" y="150" width="339" height="76" rx="10" fill="#FFFFFF" stroke="#0D9488" stroke-width="1.8"/>
    <text x="872" y="177" text-anchor="middle" class="box-title">ASGI Server — Uvicorn 0.53.0 + run.py</text>
    <text x="872" y="198" text-anchor="middle" class="box-sub">Auto port scan (8000→8014) • UTF-8 Windows safe</text>
    <text x="872" y="214" text-anchor="middle" class="small">Also deployable via Dockerfile / Procfile / render.yaml</text>
  </g>

  <g filter="url(#shadow)">
    <rect x="703" y="248" width="339" height="222" rx="10" fill="#FFFFFF" stroke="#0F766E" stroke-width="2"/>
    <text x="872" y="276" text-anchor="middle" class="box-title">FastAPI 0.141.1 REST API (app.py)</text>
    <text x="720" y="300" class="small mono" fill="#0F766E">GET  /api/events</text><text x="862" y="300" class="small">Filter, Haversine, sort</text>
    <text x="720" y="321" class="small mono" fill="#2563EB">POST /api/events</text><text x="862" y="321" class="small">Validate &amp; publish</text>
    <text x="720" y="342" class="small mono" fill="#7C3AED">POST /api/events/{id}/attend</text><text x="935" y="342" class="small">RSVP +1</text>
    <text x="720" y="363" class="small mono" fill="#D97706">POST /api/events/seed</text><text x="888" y="363" class="small">Seed 3–20 demos</text>
    <text x="720" y="384" class="small mono" fill="#0F766E">GET  /api/categories</text><text x="880" y="384" class="small">8 category specs</text>
    <text x="720" y="405" class="small mono" fill="#475569">GET  /, /static/*, /docs</text><text x="898" y="405" class="small">SPA &amp; OpenAPI</text>
    <rect x="720" y="421" width="305" height="36" rx="7" fill="#ECFDF5" stroke="#6EE7B7"/>
    <text x="872" y="437" text-anchor="middle" class="small" font-weight="700" fill="#065F46">CORS Middleware • Startup Hook • Lifecycle Engine</text>
    <text x="872" y="451" text-anchor="middle" class="small" fill="#047857">compute_event_status(): ongoing | soon | today | ended</text>
  </g>

  <g filter="url(#shadow)">
    <rect x="703" y="492" width="162" height="122" rx="10" fill="#FFFFFF" stroke="#2563EB" stroke-width="1.8"/>
    <text x="784" y="519" text-anchor="middle" class="box-title">Pydantic 2.13.5</text>
    <text x="784" y="537" text-anchor="middle" class="small mono">(models.py)</text>
    <text x="716" y="560" class="small">• EventCreate</text>
    <text x="716" y="577" class="small">• EventResponse</text>
    <text x="716" y="594" class="small">• SeedRequest / RSVP</text>
  </g>

  <g filter="url(#shadow)">
    <rect x="880" y="492" width="162" height="122" rx="10" fill="#FFFFFF" stroke="#D97706" stroke-width="1.8"/>
    <text x="961" y="519" text-anchor="middle" class="box-title">Seeder Module</text>
    <text x="961" y="537" text-anchor="middle" class="small mono">(seeder.py)</text>
    <text x="893" y="560" class="small">• 8 Bengaluru hubs</text>
    <text x="893" y="577" class="small">• 7 categories × 3</text>
    <text x="893" y="594" class="small">• Polar rand coords</text>
  </g>

  <g filter="url(#shadow)">
    <rect x="703" y="636" width="339" height="148" rx="10" fill="#FFFFFF" stroke="#0F172A" stroke-width="1.8"/>
    <text x="872" y="663" text-anchor="middle" class="box-title">Database Access Layer (database.py)</text>
    <text x="872" y="685" text-anchor="middle" class="box-sub">Python <tspan class="mono">sqlite3</tspan> • Row Factory • Parameterized SQL</text>
    <rect x="723" y="700" width="299" height="68" rx="8" fill="#EFF6FF" stroke="#93C5FD"/>
    <text x="872" y="720" text-anchor="middle" class="badge" fill="#1E40AF">CUSTOM REGISTERED SQL FUNCTION</text>
    <text x="872" y="739" text-anchor="middle" class="small mono" fill="#0F172A">conn.create_function("haversine", 4, fn)</text>
    <text x="872" y="757" text-anchor="middle" class="small" fill="#334155">Great-circle distance (R = 6371 km) inside WHERE</text>
  </g>

  <!-- Layer 4: Data & External Services Column -->
  <rect x="1125" y="90" width="445" height="330" rx="14" fill="#FFFBEB" stroke="#FCD34D" stroke-width="1.8"/>
  <rect x="1125" y="90" width="445" height="36" rx="14" fill="#B45309"/>
  <rect x="1125" y="112" width="445" height="14" fill="#B45309"/>
  <text x="1347" y="113" text-anchor="middle" class="layer-title" fill="#FFFFFF">DATA PERSISTENCE LAYER</text>

  <g filter="url(#shadow)">
    <ellipse cx="1347" cy="180" rx="145" ry="26" fill="#FDE68A" stroke="#B45309" stroke-width="2"/>
    <rect x="1202" y="180" width="290" height="150" fill="#FEF3C7" stroke="#B45309" stroke-width="2"/>
    <line x1="1202" y1="180" x2="1492" y2="180" stroke="#FEF3C7" stroke-width="3"/>
    <ellipse cx="1347" cy="330" rx="145" ry="26" fill="#FEF3C7" stroke="#B45309" stroke-width="2"/>
    <ellipse cx="1347" cy="180" rx="145" ry="26" fill="#FDE68A" stroke="#B45309" stroke-width="2"/>
    <text x="1347" y="218" text-anchor="middle" class="box-title" fill="#78350F">SQLite 3 Database</text>
    <text x="1347" y="236" text-anchor="middle" class="small mono" fill="#92400E">data/nearnow.db</text>
    <text x="1347" y="259" text-anchor="middle" class="box-sub">Table: <tspan class="mono" font-weight="700">events</tspan> (14 columns, PK: id)</text>
    <text x="1347" y="278" text-anchor="middle" class="small">Indexes: idx_events_lat_lng</text>
    <text x="1347" y="294" text-anchor="middle" class="small">idx_events_category</text>
    <text x="1347" y="317" text-anchor="middle" class="small" font-weight="700" fill="#92400E">49 Active Bengaluru Rows (Live)</text>
  </g>

  <text x="1347" y="388" text-anchor="middle" class="small">Zero DB server setup • Portable single file</text>
  <text x="1347" y="405" text-anchor="middle" class="small">Persistent disk mounted at /app/data on Render</text>

  <!-- External Services Box -->
  <rect x="1125" y="448" width="445" height="362" rx="14" fill="#F5F3FF" stroke="#C4B5FD" stroke-width="1.8"/>
  <rect x="1125" y="448" width="445" height="36" rx="14" fill="#5B21B6"/>
  <rect x="1125" y="470" width="445" height="14" fill="#5B21B6"/>
  <text x="1347" y="471" text-anchor="middle" class="layer-title" fill="#FFFFFF">EXTERNAL SERVICES &amp; CDNs</text>

  <g filter="url(#shadow)">
    <rect x="1152" y="505" width="391" height="82" rx="10" fill="#FFFFFF" stroke="#7C3AED" stroke-width="1.8"/>
    <text x="1347" y="532" text-anchor="middle" class="box-title">OpenStreetMap Tile Server</text>
    <text x="1347" y="553" text-anchor="middle" class="small mono" fill="#6D28D9">https://tile.openstreetmap.org/{z}/{x}/{y}.png</text>
    <text x="1347" y="572" text-anchor="middle" class="small">Free raster map tiles • No API key • No watermark</text>
  </g>

  <g filter="url(#shadow)">
    <rect x="1152" y="605" width="391" height="62" rx="10" fill="#FFFFFF" stroke="#6366F1" stroke-width="1.6"/>
    <text x="1347" y="631" text-anchor="middle" class="box-title">Tailwind CSS CDN</text>
    <text x="1347" y="651" text-anchor="middle" class="small mono">https://cdn.tailwindcss.com (Utility styling)</text>
  </g>

  <g filter="url(#shadow)">
    <rect x="1152" y="683" width="391" height="54" rx="10" fill="#FFFFFF" stroke="#6366F1" stroke-width="1.6"/>
    <text x="1347" y="707" text-anchor="middle" class="box-title">Google Fonts CDN</text>
    <text x="1347" y="726" text-anchor="middle" class="small">Plus Jakarta Sans typography (400–800)</text>
  </g>

  <g filter="url(#shadow)">
    <rect x="1152" y="751" width="391" height="44" rx="10" fill="#F8FAFC" stroke="#94A3B8" stroke-width="1.4" stroke-dasharray="4,3"/>
    <text x="1347" y="777" text-anchor="middle" class="small" font-weight="600" fill="#475569">cdnjs Fallback: Leaflet 1.9.4 (if local vendor fails)</text>
  </g>

  <!-- ARROWS / FLOWS -->
  <!-- Browser <-> Frontend -->
  <line x1="243" y1="220" x2="326" y2="220" stroke="#2563EB" stroke-width="2.2" marker-end="url(#arr-blue)" marker-start="url(#arr-teal)"/>
  <text x="284" y="210" text-anchor="middle" class="flow-label">DOM / Events</text>
  <line x1="243" y1="400" x2="326" y2="380" stroke="#0D9488" stroke-width="2" marker-end="url(#arr-teal)" marker-start="url(#arr-teal)"/>
  <text x="285" y="373" text-anchor="middle" class="ret-label">Read/Write</text>
  <line x1="243" y1="575" x2="326" y2="545" stroke="#7C3AED" stroke-width="2" marker-end="url(#arr-purple)"/>
  <text x="284" y="544" text-anchor="middle" class="small" font-weight="700" fill="#6D28D9">Lat/Lng</text>

  <!-- Frontend <-> Backend (HTTP REST / JSON) -->
  <line x1="597" y1="335" x2="701" y2="335" stroke="#2563EB" stroke-width="2.6" marker-end="url(#arr-blue)"/>
  <text x="649" y="324" text-anchor="middle" class="flow-label">HTTP REST</text>
  <text x="649" y="352" text-anchor="middle" class="small" fill="#1E40AF">GET / POST</text>

  <line x1="701" y1="395" x2="597" y2="395" stroke="#0D9488" stroke-width="2.6" stroke-dasharray="6,3" marker-end="url(#arr-teal)"/>
  <text x="649" y="386" text-anchor="middle" class="ret-label">JSON Payload</text>
  <text x="649" y="411" text-anchor="middle" class="small" fill="#0F766E">200 OK / 404 / 422</text>

  <!-- Backend <-> Database -->
  <line x1="1042" y1="688" x2="1200" y2="275" stroke="#D97706" stroke-width="2.2" marker-end="url(#arr-amber)" marker-start="url(#arr-amber)"/>
  <rect x="1064" y="395" width="54" height="34" rx="5" fill="#FFFFFF" stroke="#FCD34D"/>
  <text x="1091" y="409" text-anchor="middle" class="small" font-weight="700" fill="#92400E">SQL</text>
  <text x="1091" y="423" text-anchor="middle" class="small" fill="#B45309">Rows</text>

  <!-- FastAPI -> Pydantic & Seeder -->
  <line x1="784" y1="470" x2="784" y2="490" stroke="#2563EB" stroke-width="2" marker-end="url(#arr-blue)"/>
  <line x1="961" y1="470" x2="961" y2="490" stroke="#D97706" stroke-width="2" marker-end="url(#arr-amber)"/>
  <line x1="961" y1="614" x2="961" y2="634" stroke="#0F172A" stroke-width="1.8" marker-end="url(#arr-navy)"/>

  <!-- Leaflet -> OSM Tile Server -->
  <path d="M597,575 L640,575 L640,832 L1094,832 L1094,546 L1150,546" fill="none" stroke="#7C3AED" stroke-width="2.1" stroke-dasharray="6,3" marker-end="url(#arr-purple)"/>
  <rect x="768" y="820" width="224" height="22" rx="6" fill="#EDE9FE" stroke="#C4B5FD"/>
  <text x="880" y="835" text-anchor="middle" class="small" font-weight="700" fill="#5B21B6">HTTPS GET Map Tiles (z/x/y.png)</text>
"""
    return wrap_html(s, 1600, 860)


# =====================================================================
# 2. UML USE CASE DIAGRAM (1600x860)
# =====================================================================
def draw_actor(x, y, label1, label2="", color="#0F172A"):
    return f"""
  <g>
    <circle cx="{x}" cy="{y}" r="18" fill="#EFF6FF" stroke="{color}" stroke-width="2.6"/>
    <line x1="{x}" y1="{y+18}" x2="{x}" y2="{y+64}" stroke="{color}" stroke-width="2.6"/>
    <line x1="{x-26}" y1="{y+36}" x2="{x+26}" y2="{y+36}" stroke="{color}" stroke-width="2.6"/>
    <line x1="{x}" y1="{y+64}" x2="{x-22}" y2="{y+94}" stroke="{color}" stroke-width="2.6"/>
    <line x1="{x}" y1="{y+64}" x2="{x+22}" y2="{y+94}" stroke="{color}" stroke-width="2.6"/>
    <text x="{x}" y="{y+114}" text-anchor="middle" class="box-title" fill="{color}">{label1}</text>
    <text x="{x}" y="{y+131}" text-anchor="middle" class="small">{label2}</text>
  </g>"""

def draw_uc(cx, cy, rx, ry, text1, text2="", fill="#FFFFFF", stroke="#2563EB"):
    t2 = f'<text x="{cx}" y="{cy+13}" text-anchor="middle" class="small" fill="#334155">{text2}</text>' if text2 else ""
    ty = cy - 2 if text2 else cy + 4
    return f"""
  <g filter="url(#shadow)">
    <ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>
    <text x="{cx}" y="{ty}" text-anchor="middle" class="label" fill="#0F172A">{text1}</text>
    {t2}
  </g>"""

def diagram_use_case():
    s = """
  <text x="40" y="42" class="title">UML Use Case Diagram — NearNow System</text>
  <text x="40" y="64" class="subtitle">Actors, Functional Boundaries, «include» and «extend» Relationships (No Authentication / No Admin Panel in MVP)</text>

  <!-- System Boundary -->
  <rect x="275" y="92" width="1040" height="726" rx="16" fill="#F8FAFC" stroke="#0F172A" stroke-width="2.5"/>
  <rect x="275" y="92" width="1040" height="38" rx="16" fill="#0F172A"/>
  <rect x="275" y="114" width="1040" height="16" fill="#0F172A"/>
  <text x="795" y="117" text-anchor="middle" class="layer-title" fill="#FFFFFF">NearNow Local Activity Discovery System (System Boundary)</text>
"""
    # Left Actors
    s += draw_actor(130, 250, "Local Explorer", "(End User)", "#1E40AF")
    s += draw_actor(130, 560, "Event Organizer", "(Contributor)", "#0F766E")
    # Generalization arrow: Event Organizer inherits from Local Explorer
    s += """<line x1="130" y1="530" x2="130" y2="395" stroke="#0F172A" stroke-width="2"/>
  <polygon points="130,387 122,402 138,402" fill="#FFFFFF" stroke="#0F172A" stroke-width="2"/>
  <text x="142" y="468" class="small" font-style="italic">inherits</text>"""

    # Right Actors (External Systems)
    s += draw_actor(1465, 225, "Browser GPS", "(Geolocation API)", "#6D28D9")
    s += draw_actor(1465, 445, "OpenStreetMap", "(Tile Server)", "#0284C7")
    s += draw_actor(1465, 665, "Developer / Reviewer", "(Swagger /docs)", "#B45309")

    # Core Use Cases (Main column)
    s += draw_uc(515, 195, 145, 34, "Discover Nearby Activities", "GET /api/events", "#EFF6FF", "#2563EB")
    s += draw_uc(515, 290, 145, 32, "Switch Bengaluru Hub", "(8 Preset Neighborhoods)")
    s += draw_uc(515, 380, 145, 32, "Adjust Search Radius", "(1, 2, 5, 10 km)")
    s += draw_uc(515, 470, 145, 32, "Filter by Category / Time", "(7 Categories • Now / Today)")
    s += draw_uc(515, 560, 145, 32, "View Pin Popup & Focus", "(Map ↔ Feed Sync)")
    s += draw_uc(515, 650, 145, 32, "Publish Pop-up Activity", "POST /api/events", "#ECFDF5", "#0F766E")
    s += draw_uc(515, 745, 145, 32, "RSVP (\"I'm Going\" +1)", "POST /attend + localStorage", "#ECFDF5", "#0F766E")

    # Included / Extended Use Cases (Right inner column)
    s += draw_uc(965, 180, 140, 30, "Compute Haversine", "Distance in SQLite", "#FEF3C7", "#D97706")
    s += draw_uc(965, 260, 140, 30, "Compute Status Badge", "(Ongoing / Soon / Ended)", "#FEF3C7", "#D97706")
    s += draw_uc(965, 345, 140, 30, "Request Live GPS", "navigator.geolocation", "#F5F3FF", "#7C3AED")
    s += draw_uc(965, 430, 140, 30, "Render Map Tiles", "Leaflet.js + OSM", "#E0F2FE", "#0284C7")
    s += draw_uc(965, 515, 140, 30, "Search by Keyword", "(Debounced 200 ms)", "#FFFFFF", "#64748B")
    s += draw_uc(965, 595, 140, 30, "Seed Demo Activities", "POST /api/events/seed", "#FFF7ED", "#EA580C")
    s += draw_uc(965, 675, 140, 30, "Validate Payload", "Pydantic EventCreate", "#ECFDF5", "#059669")
    s += draw_uc(965, 755, 140, 30, "Inspect OpenAPI Docs", "GET /docs (Swagger UI)", "#FEF9C3", "#CA8A04")

    # Associations: Local Explorer -> Use Cases
    for cy in [195, 290, 380, 470, 560, 745]:
        s += f'<line x1="162" y1="290" x2="370" y2="{cy}" stroke="#1E40AF" stroke-width="1.6"/>'
    # Event Organizer -> Publish
    s += '<line x1="162" y1="600" x2="370" y2="650" stroke="#0F766E" stroke-width="2"/>'

    # <<include>> dashed arrows
    includes = [
        (660, 188, 825, 180, "«include»"),
        (660, 204, 825, 258, "«include»"),
        (660, 290, 825, 345, "«extend»"),
        (660, 558, 825, 433, "«include»"),
        (660, 472, 825, 514, "«extend»"),
        (650, 215, 830, 588, "«extend»"),
        (660, 652, 825, 674, "«include»"),
    ]
    for x1, y1, x2, y2, tag in includes:
        col = "#D97706" if tag == "«extend»" else "#2563EB"
        s += f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="1.5" stroke-dasharray="6,4" marker-end="url(#arr-open)"/>'
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - 5
        s += f'<rect x="{mx-31}" y="{my-10}" width="62" height="15" rx="3" fill="#F8FAFC"/>'
        s += f'<text x="{mx}" y="{my+1}" text-anchor="middle" class="small" font-weight="700" fill="{col}">{tag}</text>'

    # Right Actor Associations
    s += '<line x1="1105" y1="345" x2="1438" y2="265" stroke="#6D28D9" stroke-width="1.7"/>'
    s += '<line x1="1105" y1="430" x2="1438" y2="480" stroke="#0284C7" stroke-width="1.7"/>'
    s += '<line x1="1105" y1="755" x2="1438" y2="705" stroke="#B45309" stroke-width="1.7"/>'

    # Legend at bottom
    s += """
  <rect x="30" y="768" width="225" height="62" rx="8" fill="#FFFFFF" stroke="#CBD5E1"/>
  <line x1="45" y1="787" x2="88" y2="787" stroke="#2563EB" stroke-width="1.8" stroke-dasharray="5,3" marker-end="url(#arr-open)"/>
  <text x="98" y="791" class="small" font-weight="700" fill="#2563EB">«include» (mandatory)</text>
  <line x1="45" y1="812" x2="88" y2="812" stroke="#D97706" stroke-width="1.8" stroke-dasharray="5,3" marker-end="url(#arr-open)"/>
  <text x="98" y="816" class="small" font-weight="700" fill="#D97706">«extend» (conditional)</text>
"""
    return wrap_html(s, 1600, 860)


# =====================================================================
# 3. UML ACTIVITY DIAGRAM — SWIMLANES (1600x860)
# =====================================================================
def act_box(x, y, w, h, line1, line2="", fill="#FFFFFF", stroke="#2563EB"):
    t2 = f'<text x="{x+w/2}" y="{y+h/2+12}" text-anchor="middle" class="small" fill="#475569">{line2}</text>' if line2 else ""
    t1y = y + h/2 - 2 if line2 else y + h/2 + 4
    return f"""
  <g filter="url(#shadow)">
    <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{stroke}" stroke-width="2"/>
    <text x="{x+w/2}" y="{t1y}" text-anchor="middle" class="label" fill="#0F172A">{line1}</text>
    {t2}
  </g>"""

def diamond(cx, cy, dx, dy, t1, t2=""):
    t2e = f'<text x="{cx}" y="{cy+12}" text-anchor="middle" class="small" font-weight="700" fill="#92400E">{t2}</text>' if t2 else ""
    t1y = cy - 1 if t2 else cy + 4
    return f"""
  <polygon points="{cx},{cy-dy} {cx+dx},{cy} {cx},{cy+dy} {cx-dx},{cy}" fill="#FEF3C7" stroke="#D97706" stroke-width="2"/>
  <text x="{cx}" y="{t1y}" text-anchor="middle" class="small" font-weight="700" fill="#78350F">{t1}</text>{t2e}"""

def diagram_activity():
    s = """
  <text x="40" y="42" class="title">UML Activity Diagram — Discovery, Publish &amp; RSVP Workflow</text>
  <text x="40" y="64" class="subtitle">Swimlane Activity Flow across User, Frontend SPA, FastAPI Backend, and SQLite Database</text>

  <!-- 4 Swimlanes -->
  <rect x="30" y="88" width="380" height="742" fill="#F8FAFC" stroke="#94A3B8" stroke-width="1.6"/>
  <rect x="410" y="88" width="400" height="742" fill="#EFF6FF" stroke="#94A3B8" stroke-width="1.6"/>
  <rect x="810" y="88" width="400" height="742" fill="#F0FDF4" stroke="#94A3B8" stroke-width="1.6"/>
  <rect x="1210" y="88" width="360" height="742" fill="#FFFBEB" stroke="#94A3B8" stroke-width="1.6"/>

  <rect x="30" y="88" width="380" height="36" fill="#0F172A"/>
  <rect x="410" y="88" width="400" height="36" fill="#1E40AF"/>
  <rect x="810" y="88" width="400" height="36" fill="#0F766E"/>
  <rect x="1210" y="88" width="360" height="36" fill="#B45309"/>

  <text x="220" y="111" text-anchor="middle" class="layer-title" fill="#FFFFFF">USER</text>
  <text x="610" y="111" text-anchor="middle" class="layer-title" fill="#FFFFFF">FRONTEND SPA (app.js)</text>
  <text x="1010" y="111" text-anchor="middle" class="layer-title" fill="#FFFFFF">FASTAPI BACKEND (app.py)</text>
  <text x="1390" y="111" text-anchor="middle" class="layer-title" fill="#FFFFFF">SQLITE DB (nearnow.db)</text>

  <!-- Start Node -->
  <circle cx="220" cy="158" r="14" fill="#0F172A"/>
  <text x="242" y="162" text-anchor="start" class="small" font-weight="700" fill="#0F172A">Start</text>
"""
    # Row 1: Open App -> Init Map -> GET /api/events -> Haversine Query
    s += act_box(110, 198, 220, 48, "Open NearNow App", "http://127.0.0.1:8001", "#FFFFFF", "#0F172A")
    s += act_box(490, 198, 240, 48, "Init Leaflet + Indiranagar", "Load OSM tiles &amp; radius ring", "#FFFFFF", "#2563EB")
    s += act_box(890, 198, 240, 48, "GET /api/events", "Parse lat, lng, radius, filters", "#FFFFFF", "#0F766E")
    s += act_box(1275, 198, 230, 48, "Execute SQL Query", "haversine() ≤ radius_km", "#FFFFFF", "#B45309")

    # Row 2: Compute status & sort -> Render Pins & Cards
    s += act_box(890, 290, 240, 50, "Compute Status &amp; Sort", "ongoing→soon→today, dist ASC", "#FFFFFF", "#0F766E")
    s += act_box(490, 290, 240, 50, "Render Map Pins &amp; Feed", "Bind popups + active glow", "#FFFFFF", "#2563EB")

    # Decision: User Action?
    s += diamond(220, 388, 95, 36, "Choose Action?", "Filter / Post / RSVP")

    # Branch A: Filter / Hub / GPS / Radius
    s += act_box(70, 466, 220, 48, "Switch Hub / Radius / Filter", "or click map / GPS / search", "#EFF6FF", "#2563EB")

    # Branch B: Publish New Activity
    s += act_box(490, 456, 240, 50, "Fill \"Post Pop-up\" Modal", "Category, Title, Spot, Duration", "#ECFDF5", "#0F766E")
    s += diamond(1010, 481, 108, 38, "Pydantic Valid?", "EventCreate rules")
    s += act_box(895, 558, 230, 44, "Return 422 Error", "Show validation feedback", "#FEE2E2", "#DC2626")
    s += act_box(1275, 456, 230, 50, "INSERT INTO events", "id=evt_xxxx, attendees=1", "#FFFFFF", "#B45309")

    # Branch C: RSVP
    s += act_box(490, 628, 240, 48, "Click \"+1 I'm Going\"", "Check localStorage guard", "#FFFFFF", "#7C3AED")
    s += diamond(610, 728, 96, 34, "Already Going?", "in Set?")
    s += act_box(890, 628, 240, 48, "POST /events/{id}/attend", "Verify row exists (else 404)", "#FFFFFF", "#0F766E")
    s += act_box(1275, 628, 230, 48, "UPDATE attendees + 1", "Commit &amp; return new count", "#FFFFFF", "#B45309")
    s += act_box(490, 760, 0, 0, "") # placeholder unused

    # Toast & Refresh + End Node
    s += act_box(100, 636, 220, 48, "View Updated Count &amp; Toast", "Button turns ✓ Attending", "#ECFDF5", "#059669")
    s += """
  <circle cx="210" cy="764" r="18" fill="#FFFFFF" stroke="#0F172A" stroke-width="2.5"/>
  <circle cx="210" cy="764" r="11" fill="#0F172A"/>
  <text x="210" y="799" text-anchor="middle" class="small" font-weight="700">End</text>
"""
    # Alt toast for duplicate RSVP
    s += act_box(760, 756, 220, 42, "Show Toast: Already Going", "Skip API request", "#FEF3C7", "#D97706")

    # Arrows
    arrows = [
        # Start -> Open -> Init -> GET -> SQL
        "M220,172 L220,196",
        "M330,222 L488,222",
        "M730,222 L888,222",
        "M1130,222 L1273,222",
        # SQL -> Compute -> Render -> Choose Action
        "M1390,246 L1390,315 L1132,315",
        "M890,315 L732,315",
        "M490,315 L220,315 L220,350",
        # Choose -> Filter -> loop to GET
        "M180,418 L180,464",
        # Choose -> Post modal -> Pydantic
        "M315,388 L610,388 L610,454",
        "M730,481 L900,481",
        # Pydantic YES -> INSERT
        "M1118,481 L1273,481",
        # Pydantic NO -> 422
        "M1010,519 L1010,556",
        # INSERT -> Refresh Feed
        "M1390,506 L1390,536 L1185,536 L1185,342 L1132,342",
        # Choose -> RSVP
        "M290,404 L375,404 L375,652 L488,652",
        # RSVP -> Already Going?
        "M610,676 L610,692",
        # Already Going YES -> Toast
        "M706,728 L870,728 L870,754",
        # Already Going NO -> POST /attend -> UPDATE -> Toast -> End
        "M690,715 L750,715 L750,652 L888,652",
        "M1130,652 L1273,652",
        "M1390,676 L1390,704 L340,704 L340,660 L322,660",
        "M210,684 L210,744",
    ]
    for path in arrows:
        s += f'<path d="{path}" fill="none" stroke="#1E293B" stroke-width="1.9" marker-end="url(#arr-navy)"/>'

    # Filter loop back dashed
    s += '<path d="M70,490 L48,490 L48,266 L1010,266 L1010,248" fill="none" stroke="#2563EB" stroke-width="1.8" stroke-dasharray="6,4" marker-end="url(#arr-blue)"/>'
    s += '<text x="190" y="261" class="flow-label">Re-query /api/events with new parameters</text>'

    # 422 back to Modal
    s += '<path d="M895,580 L550,580 L550,508" fill="none" stroke="#DC2626" stroke-width="1.6" stroke-dasharray="5,3" marker-end="url(#arr-red)"/>'

    # Labels on decision branches
    s += """
  <text x="130" y="447" class="small" font-weight="700" fill="#2563EB">Filter / Hub</text>
  <text x="430" y="381" class="small" font-weight="700" fill="#0F766E">Post Pop-up</text>
  <text x="405" y="644" class="small" font-weight="700" fill="#7C3AED">RSVP</text>
  <text x="1148" y="473" class="small" font-weight="700" fill="#059669">Yes</text>
  <text x="1020" y="542" class="small" font-weight="700" fill="#DC2626">No</text>
  <text x="720" y="721" class="small" font-weight="700" fill="#D97706">Yes</text>
  <text x="760" y="644" class="small" font-weight="700" fill="#059669">No (New)</text>
  <text x="760" y="573" class="small" font-weight="700" fill="#DC2626">User fixes input</text>
  <text x="1220" y="529" class="small" font-weight="700" fill="#0F766E">Reload &amp; flyTo new pin</text>
"""
    return wrap_html(s, 1600, 860)


# =====================================================================
# 4. DFD LEVEL 0 — CONTEXT DIAGRAM (1600x820)
# =====================================================================
def diagram_dfd0():
    s = """
  <text x="40" y="42" class="title">Data Flow Diagram — Level 0 (Context Diagram)</text>
  <text x="40" y="64" class="subtitle">High-Level System Boundary Showing External Entities and All Bidirectional Data Flows</text>

  <!-- Central Process 0.0 -->
  <g filter="url(#shadow)">
    <circle cx="800" cy="435" r="158" fill="#EFF6FF" stroke="#1E40AF" stroke-width="3.5"/>
    <circle cx="800" cy="435" r="144" fill="#FFFFFF" stroke="#93C5FD" stroke-width="1.5" stroke-dasharray="6,4"/>
    <rect x="748" y="346" width="104" height="28" rx="14" fill="#1E40AF"/>
    <text x="800" y="365" text-anchor="middle" class="badge" fill="#FFFFFF" font-size="13">PROCESS 0.0</text>
    <text x="800" y="408" text-anchor="middle" font-size="22" font-weight="800" fill="#0F172A">NearNow</text>
    <text x="800" y="434" text-anchor="middle" class="box-title" fill="#1E3A8A">Local Temporary Activity</text>
    <text x="800" y="455" text-anchor="middle" class="box-title" fill="#1E3A8A">Discovery System</text>
    <text x="800" y="485" text-anchor="middle" class="small">FastAPI + SQLite + Leaflet SPA</text>
    <text x="800" y="505" text-anchor="middle" class="small mono" fill="#2563EB">Haversine • REST API</text>
  </g>

  <!-- External Entity 1: Local Explorer (Top Left) -->
  <g filter="url(#shadow)">
    <rect x="75" y="160" width="275" height="140" rx="8" fill="#FFFFFF" stroke="#0F172A" stroke-width="2.5"/>
    <rect x="75" y="160" width="275" height="32" rx="8" fill="#0F172A"/>
    <rect x="75" y="180" width="275" height="12" fill="#0F172A"/>
    <text x="212" y="181" text-anchor="middle" class="badge" fill="#FFFFFF">EXTERNAL ENTITY E1</text>
    <text x="212" y="224" text-anchor="middle" font-size="17" font-weight="800" fill="#0F172A">Local Explorer</text>
    <text x="212" y="247" text-anchor="middle" class="box-sub">Residents, Students, Visitors</text>
    <text x="212" y="268" text-anchor="middle" class="small">Discovers, filters &amp; RSVPs</text>
    <text x="212" y="284" text-anchor="middle" class="small">to nearby activities</text>
  </g>

  <!-- External Entity 2: Event Organizer (Bottom Left) -->
  <g filter="url(#shadow)">
    <rect x="75" y="555" width="275" height="140" rx="8" fill="#FFFFFF" stroke="#0F766E" stroke-width="2.5"/>
    <rect x="75" y="555" width="275" height="32" rx="8" fill="#0F766E"/>
    <rect x="75" y="575" width="275" height="12" fill="#0F766E"/>
    <text x="212" y="576" text-anchor="middle" class="badge" fill="#FFFFFF">EXTERNAL ENTITY E2</text>
    <text x="212" y="619" text-anchor="middle" font-size="17" font-weight="800" fill="#0F172A">Event Organizer</text>
    <text x="212" y="642" text-anchor="middle" class="box-sub">Buskers, Clubs, Pop-up Hosts</text>
    <text x="212" y="663" text-anchor="middle" class="small">Posts temporary activities</text>
    <text x="212" y="679" text-anchor="middle" class="small">with pin &amp; duration</text>
  </g>

  <!-- External Entity 3: Browser Geolocation API (Top Right) -->
  <g filter="url(#shadow)">
    <rect x="1245" y="160" width="280" height="140" rx="8" fill="#FFFFFF" stroke="#6D28D9" stroke-width="2.5"/>
    <rect x="1245" y="160" width="280" height="32" rx="8" fill="#6D28D9"/>
    <rect x="1245" y="180" width="280" height="12" fill="#6D28D9"/>
    <text x="1385" y="181" text-anchor="middle" class="badge" fill="#FFFFFF">EXTERNAL ENTITY E3</text>
    <text x="1385" y="224" text-anchor="middle" font-size="17" font-weight="800" fill="#0F172A">Browser Geolocation</text>
    <text x="1385" y="247" text-anchor="middle" class="box-sub">HTML5 GPS / Location API</text>
    <text x="1385" y="268" text-anchor="middle" class="small mono">navigator.geolocation</text>
    <text x="1385" y="284" text-anchor="middle" class="small">On-demand user coordinates</text>
  </g>

  <!-- External Entity 4: OpenStreetMap Tile Server (Bottom Right) -->
  <g filter="url(#shadow)">
    <rect x="1245" y="555" width="280" height="140" rx="8" fill="#FFFFFF" stroke="#0284C7" stroke-width="2.5"/>
    <rect x="1245" y="555" width="280" height="32" rx="8" fill="#0284C7"/>
    <rect x="1245" y="575" width="280" height="12" fill="#0284C7"/>
    <text x="1385" y="576" text-anchor="middle" class="badge" fill="#FFFFFF">EXTERNAL ENTITY E4</text>
    <text x="1385" y="619" text-anchor="middle" font-size="17" font-weight="800" fill="#0F172A">OpenStreetMap</text>
    <text x="1385" y="642" text-anchor="middle" class="box-sub">Public Tile Server</text>
    <text x="1385" y="663" text-anchor="middle" class="small mono">tile.openstreetmap.org</text>
    <text x="1385" y="679" text-anchor="middle" class="small">Free PNG raster map tiles</text>
  </g>

  <!-- Directional Data Flows (Curved paired arrows) -->
  <!-- E1 -> 0.0 -->
  <path d="M350,208 C490,208 575,275 660,342" fill="none" stroke="#2563EB" stroke-width="2.4" marker-end="url(#arr-blue)"/>
  <rect x="392" y="210" width="225" height="38" rx="6" fill="#EFF6FF" stroke="#93C5FD"/>
  <text x="504" y="226" text-anchor="middle" class="flow-label">Location, Radius, Category,</text>
  <text x="504" y="241" text-anchor="middle" class="flow-label">Time, Search Keyword, RSVP</text>

  <!-- 0.0 -> E1 -->
  <path d="M645,392 C530,365 450,320 350,268" fill="none" stroke="#0D9488" stroke-width="2.4" marker-end="url(#arr-teal)"/>
  <rect x="372" y="332" width="230" height="38" rx="6" fill="#F0FDFA" stroke="#5EEAD4"/>
  <text x="487" y="348" text-anchor="middle" class="ret-label">Ranked Activity Cards, Map Pins,</text>
  <text x="487" y="363" text-anchor="middle" class="ret-label">Distance, Countdown, RSVP Count</text>

  <!-- E2 -> 0.0 -->
  <path d="M350,595 C470,555 565,525 648,488" fill="none" stroke="#0F766E" stroke-width="2.4" marker-end="url(#arr-teal)"/>
  <rect x="375" y="492" width="225" height="38" rx="6" fill="#ECFDF5" stroke="#6EE7B7"/>
  <text x="487" y="508" text-anchor="middle" class="ret-label">New Pop-up Event Details</text>
  <text x="487" y="523" text-anchor="middle" class="small" fill="#065F46">(title, category, pin, timing)</text>

  <!-- 0.0 -> E2 -->
  <path d="M666,530 C590,610 490,652 350,658" fill="none" stroke="#D97706" stroke-width="2.4" marker-end="url(#arr-amber)"/>
  <rect x="405" y="618" width="225" height="38" rx="6" fill="#FFFBEB" stroke="#FCD34D"/>
  <text x="517" y="634" text-anchor="middle" class="small" font-weight="700" fill="#B45309">Published Event ID, Pin Confirmation</text>
  <text x="517" y="649" text-anchor="middle" class="small" fill="#92400E">or Validation Error (422)</text>

  <!-- 0.0 -> E3 -->
  <path d="M936,346 C1030,275 1110,218 1243,208" fill="none" stroke="#6D28D9" stroke-width="2.4" marker-end="url(#arr-purple)"/>
  <rect x="980" y="216" width="195" height="26" rx="6" fill="#F5F3FF" stroke="#C4B5FD"/>
  <text x="1077" y="233" text-anchor="middle" class="small" font-weight="700" fill="#6D28D9">GPS Position Request</text>

  <!-- E3 -> 0.0 -->
  <path d="M1245,268 C1135,315 1050,355 954,394" fill="none" stroke="#6D28D9" stroke-width="2.4" stroke-dasharray="6,3" marker-end="url(#arr-purple)"/>
  <rect x="988" y="330" width="210" height="36" rx="6" fill="#F5F3FF" stroke="#C4B5FD"/>
  <text x="1093" y="345" text-anchor="middle" class="small" font-weight="700" fill="#5B21B6">Latitude / Longitude Coords</text>
  <text x="1093" y="359" text-anchor="middle" class="small" fill="#6D28D9">or Permission Denied Error</text>

  <!-- 0.0 -> E4 -->
  <path d="M952,486 C1045,530 1130,565 1243,596" fill="none" stroke="#0284C7" stroke-width="2.4" marker-end="url(#arr-blue)"/>
  <rect x="990" y="492" width="195" height="36" rx="6" fill="#E0F2FE" stroke="#7DD3FC"/>
  <text x="1087" y="507" text-anchor="middle" class="small" font-weight="700" fill="#0369A1">Tile HTTP Request</text>
  <text x="1087" y="521" text-anchor="middle" class="small mono" fill="#0284C7">/{z}/{x}/{y}.png</text>

  <!-- E4 -> 0.0 -->
  <path d="M1245,658 C1115,642 1015,602 932,532" fill="none" stroke="#0284C7" stroke-width="2.4" stroke-dasharray="6,3" marker-end="url(#arr-blue)"/>
  <rect x="975" y="616" width="205" height="28" rx="6" fill="#E0F2FE" stroke="#7DD3FC"/>
  <text x="1077" y="634" text-anchor="middle" class="small" font-weight="700" fill="#0369A1">Raster Map Tile Images (PNG)</text>

  <!-- Bottom note -->
  <rect x="520" y="742" width="560" height="44" rx="10" fill="#F1F5F9" stroke="#CBD5E1"/>
  <text x="800" y="761" text-anchor="middle" class="small" font-weight="700" fill="#0F172A">Standard Yourdon-DeMarco DFD Notation</text>
  <text x="800" y="776" text-anchor="middle" class="small">Rectangles = External Entities  •  Circle = Process (0.0)  •  Arrows = Directional Data Flows</text>
"""
    return wrap_html(s, 1600, 820)


# =====================================================================
# 5. DFD LEVEL 1 — DETAILED DATA FLOW DIAGRAM (1600x860)
# =====================================================================
def dfd_proc(cx, cy, num, title, sub=""):
    return f"""
  <g filter="url(#shadow)">
    <rect x="{cx-108}" y="{cy-42}" width="216" height="84" rx="16" fill="#FFFFFF" stroke="#1E40AF" stroke-width="2.2"/>
    <line x1="{cx-108}" y1="{cy-14}" x2="{cx+108}" y2="{cy-14}" stroke="#93C5FD" stroke-width="1.6"/>
    <text x="{cx}" y="{cy-23}" text-anchor="middle" class="badge" fill="#1E40AF">{num}</text>
    <text x="{cx}" y="{cy+8}" text-anchor="middle" class="label" fill="#0F172A">{title}</text>
    <text x="{cx}" y="{cy+27}" text-anchor="middle" class="small" fill="#475569">{sub}</text>
  </g>"""

def dfd_store(x, y, w, h, code, name):
    return f"""
  <g filter="url(#shadow)">
    <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#FEF3C7" stroke="none"/>
    <line x1="{x}" y1="{y}" x2="{x+w}" y2="{y}" stroke="#B45309" stroke-width="2.4"/>
    <line x1="{x}" y1="{y+h}" x2="{x+w}" y2="{y+h}" stroke="#B45309" stroke-width="2.4"/>
    <line x1="{x}" y1="{y}" x2="{x}" y2="{y+h}" stroke="#B45309" stroke-width="2.4"/>
    <line x1="{x+46}" y1="{y}" x2="{x+46}" y2="{y+h}" stroke="#B45309" stroke-width="1.8"/>
    <text x="{x+23}" y="{y+h/2+5}" text-anchor="middle" class="badge" fill="#78350F">{code}</text>
    <text x="{x+46+(w-46)/2}" y="{y+h/2+5}" text-anchor="middle" class="label" fill="#78350F">{name}</text>
  </g>"""

def diagram_dfd1():
    s = """
  <text x="40" y="42" class="title">Data Flow Diagram — Level 1 (Detailed Decomposition)</text>
  <text x="40" y="64" class="subtitle">Six Core Processes, Two Data Stores (SQLite + localStorage), and Complete Data Flows</text>

  <!-- External Entities on Left & Right -->
  <rect x="28" y="135" width="165" height="90" rx="6" fill="#0F172A"/>
  <text x="110" y="176" text-anchor="middle" class="box-title" fill="#FFFFFF">Local Explorer</text>
  <text x="110" y="196" text-anchor="middle" class="small" fill="#CBD5E1">(User / Browser)</text>

  <rect x="28" y="430" width="165" height="90" rx="6" fill="#0F766E"/>
  <text x="110" y="471" text-anchor="middle" class="box-title" fill="#FFFFFF">Event Organizer</text>
  <text x="110" y="491" text-anchor="middle" class="small" fill="#CCFBF1">(Pop-up Creator)</text>

  <rect x="1398" y="128" width="172" height="80" rx="6" fill="#6D28D9"/>
  <text x="1484" y="164" text-anchor="middle" class="box-title" fill="#FFFFFF">Browser GPS</text>
  <text x="1484" y="184" text-anchor="middle" class="small" fill="#EDE9FE">Geolocation API</text>

  <rect x="1398" y="255" width="172" height="80" rx="6" fill="#0284C7"/>
  <text x="1484" y="291" text-anchor="middle" class="box-title" fill="#FFFFFF">OpenStreetMap</text>
  <text x="1484" y="311" text-anchor="middle" class="small" fill="#E0F2FE">Tile Server (PNG)</text>
"""
    # Processes
    s += dfd_proc(430, 175, "1.0", "Manage Location & Map", "Hub / Click / GPS / Leaflet")
    s += dfd_proc(785, 175, "2.0", "Query & Filter Events", "Haversine ≤ radius, SQL LIKE")
    s += dfd_proc(1125, 175, "3.0", "Compute Status & Rank", "ongoing → soon → today")
    s += dfd_proc(430, 475, "4.0", "Validate & Publish Event", "Pydantic EventCreate + UUID")
    s += dfd_proc(785, 650, "5.0", "Process RSVP Attendance", "Dedup + atomic attendees + 1")
    s += dfd_proc(1125, 650, "6.0", "Generate Demo Seed Data", "8 BLR hubs • 7 categories")

    # Data Stores
    s += dfd_store(640, 438, 305, 66, "D1", "events  (SQLite nearnow.db)")
    s += dfd_store(285, 670, 260, 62, "D2", "nearnow_attending (localStorage)")

    # Flows
    flows = [
        # Explorer <-> 1.0
        ("M193,165 L320,165", "#2563EB", "Hub / click / radius", 256, 155),
        ("M320,190 L193,190", "#0D9488", "Rendered map", 256, 206),
        # 1.0 <-> GPS & OSM (routed cleanly via top band)
        ("M430,133 L430,104 L1484,104 L1484,126", "#6D28D9", "GPS req / lat, lng coords", 940, 97),
        ("M538,200 L570,200 L570,295 L1396,295", "#0284C7", "Tile req /{z}/{x}/{y}.png  ⇄  PNG map tiles", 1040, 287),
        # 1.0 -> 2.0
        ("M538,162 L675,162", "#2563EB", "lat, lng, radius, filters", 607, 152),
        # 2.0 <-> D1
        ("M785,436 L785,219", "#B45309", "Matching rows (dist_km)", 865, 360),
        ("M745,219 L745,436", "#B45309", "SELECT + haversine", 672, 360),
        # 2.0 -> 3.0
        ("M893,175 L1015,175", "#2563EB", "Filtered rows", 954, 164),
        # 3.0 -> Explorer (via bottom-top return lane)
        ("M1125,217 L1125,248 L595,248 L595,218 L540,218", "#0D9488", "JSON: ranked cards + countdown badges", 945, 240),
        # Organizer -> 4.0
        ("M193,465 L320,465", "#0F766E", "Event form data", 256, 455),
        ("M320,492 L193,492", "#D97706", "ID / 422 error", 256, 509),
        # 4.0 -> D1
        ("M538,471 L638,471", "#0F766E", "INSERT row", 588, 461),
        # Explorer -> 5.0 (via left gutter)
        ("M110,225 L110,362 L245,362 L245,622 L675,622", "#7C3AED", "RSVP click (event_id)", 395, 613),
        # 5.0 <-> D2
        ("M675,688 L547,688", "#D97706", "Save ID", 611, 680),
        ("M547,712 L675,712", "#D97706", "Check dup", 611, 728),
        # 5.0 <-> D1
        ("M785,606 L785,506", "#B45309", "UPDATE attendees+1", 720, 560),
        ("M818,506 L818,606", "#0D9488", "new_count", 856, 560),
        # 6.0 -> D1
        ("M1125,606 L1125,471 L947,471", "#EA580C", "INSERT 6–48 seeded events", 1070, 460),
    # Organizer/Startup -> 6.0
        ("M1310,650 L1235,650", "#EA580C", "POST /seed", 1272, 639),
    ]
    for d, col, lbl, lx, ly in flows:
        s += f'<path d="{d}" fill="none" stroke="{col}" stroke-width="2" marker-end="url(#arr-navy)"/>'
        s += f'<text x="{lx}" y="{ly}" text-anchor="middle" class="small" font-weight="700" fill="{col}">{lbl}</text>'

    s += """
  <rect x="1310" y="618" width="160" height="64" rx="6" fill="#FFF7ED" stroke="#EA580C" stroke-width="2"/>
  <text x="1390" y="646" text-anchor="middle" class="label" fill="#9A3412">Startup / Empty</text>
  <text x="1390" y="665" text-anchor="middle" class="small" fill="#C2410C">Feed Trigger</text>

  <!-- Legend -->
  <rect x="30" y="772" width="1540" height="54" rx="10" fill="#F1F5F9" stroke="#CBD5E1"/>
  <text x="800" y="795" text-anchor="middle" class="label" fill="#0F172A">DFD Level 1 Notation Legend</text>
  <text x="800" y="814" text-anchor="middle" class="small">Solid Rectangles = External Entities   •   Rounded Boxes (1.0–6.0) = Processes   •   Open-Right Rectangles (D1, D2) = Data Stores   •   Arrows = Data Flows</text>
"""
    return wrap_html(s, 1600, 860)


# =====================================================================
# 6. UML SEQUENCE DIAGRAM (1600x880)
# =====================================================================
def diagram_sequence():
    lifelines = [
        (135, "User", "(Explorer / Host)", "#0F172A"),
        (385, "Browser SPA", "static/app.js", "#1E40AF"),
        (645, "Leaflet Map", "vendor/leaflet.js", "#0284C7"),
        (925, "FastAPI Server", "backend/app.py", "#0F766E"),
        (1205, "SQLite DB", "data/nearnow.db", "#B45309"),
        (1465, "OSM Tile Server", "tile.osm.org", "#6D28D9"),
    ]
    s = """
  <text x="40" y="42" class="title">UML Sequence Diagram — Core Application Interactions</text>
  <text x="40" y="64" class="subtitle">End-to-End Message Flow for (A) Activity Discovery, (B) Publishing a Pop-up, and (C) RSVP Attendance</text>
"""
    # Draw lifelines + headers
    for x, t1, t2, col in lifelines:
        s += f"""
  <g filter="url(#shadow)">
    <rect x="{x-88}" y="90" width="176" height="52" rx="8" fill="{col}"/>
    <text x="{x}" y="114" text-anchor="middle" class="label" fill="#FFFFFF">{t1}</text>
    <text x="{x}" y="131" text-anchor="middle" class="small" fill="#E2E8F0">{t2}</text>
  </g>
  <line x1="{x}" y1="142" x2="{x}" y2="835" stroke="#94A3B8" stroke-width="1.8" stroke-dasharray="6,5"/>"""

    # Combined fragment frames
    s += """
  <!-- Phase A: Discover Nearby Activities -->
  <rect x="40" y="160" width="1518" height="232" rx="6" fill="#EFF6FF" fill-opacity="0.35" stroke="#2563EB" stroke-width="1.6"/>
  <path d="M40,160 L265,160 L250,184 L40,184 Z" fill="#2563EB"/>
  <text x="54" y="176" class="badge" fill="#FFFFFF">A. DISCOVER NEARBY ACTIVITIES</text>

  <!-- Phase B: Publish New Pop-up -->
  <rect x="40" y="410" width="1265" height="218" rx="6" fill="#ECFDF5" fill-opacity="0.38" stroke="#0F766E" stroke-width="1.6"/>
  <path d="M40,410 L265,410 L250,434 L40,434 Z" fill="#0F766E"/>
  <text x="54" y="426" class="badge" fill="#FFFFFF">B. PUBLISH POP-UP (alt: Validation)</text>

  <!-- Phase C: RSVP ("I'm Going") -->
  <rect x="40" y="646" width="1265" height="175" rx="6" fill="#F5F3FF" fill-opacity="0.38" stroke="#6D28D9" stroke-width="1.6"/>
  <path d="M40,646 L250,646 L235,670 L40,670 Z" fill="#6D28D9"/>
  <text x="54" y="662" class="badge" fill="#FFFFFF">C. RSVP ATTENDANCE (+1)</text>
"""
    # Activation bars
    bars = [
        (379, 200, 178, "#93C5FD"), (639, 224, 62, "#7DD3FC"), (919, 260, 108, "#6EE7B7"),
        (1199, 286, 46, "#FCD34D"), (1459, 232, 34, "#C4B5FD"),
        (379, 456, 160, "#93C5FD"), (919, 482, 118, "#6EE7B7"), (1199, 514, 38, "#FCD34D"),
        (379, 690, 120, "#93C5FD"), (919, 718, 72, "#6EE7B7"), (1199, 740, 32, "#FCD34D"),
    ]
    for x, y, h, c in bars:
        s += f'<rect x="{x}" y="{y}" width="12" height="{h}" rx="2" fill="{c}" stroke="#334155" stroke-width="1"/>'

    def msg(x1, x2, y, label, dashed=False, col="#0F172A"):
        st = 'stroke-dasharray="6,4"' if dashed else ""
        mk = "arr-teal" if dashed else "arr-navy"
        mx = (x1 + x2) / 2
        return f"""
  <line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{col}" stroke-width="1.9" {st} marker-end="url(#{mk})"/>
  <rect x="{mx - len(label)*3.1 - 6}" y="{y-16}" width="{len(label)*6.2 + 12}" height="15" rx="3" fill="#FFFFFF" fill-opacity="0.9"/>
  <text x="{mx}" y="{y-5}" text-anchor="middle" class="small" font-weight="700" fill="{col}">{label}</text>"""

    # Phase A messages
    s += msg(135, 379, 206, "1. Select hub / radius / category", False, "#0F172A")
    s += msg(391, 639, 228, "2. flyTo(lat, lng) &amp; update L.circle", False, "#0284C7")
    s += msg(651, 1459, 238, "3. GET /{z}/{x}/{y}.png", False, "#6D28D9")
    s += msg(1459, 651, 260, "4. Raster tile PNGs", True, "#6D28D9")
    s += msg(391, 919, 276, "5. GET /api/events?lat=&amp;lng=&amp;radius_km=", False, "#1E40AF")
    s += msg(931, 1199, 296, "6. SELECT * WHERE haversine() &lt;= radius", False, "#B45309")
    s += msg(1199, 931, 326, "7. Matching rows + distance_km", True, "#0F766E")
    s += msg(919, 391, 356, "8. 200 OK JSON (status, time_badge, sorted)", True, "#0F766E")
    s += msg(379, 135, 378, "9. Render pins, badges &amp; cards", True, "#0F172A")

    # Phase B messages
    s += msg(135, 379, 462, "10. Submit \"Post Pop-up\" form", False, "#0F172A")
    s += msg(391, 919, 488, "11. POST /api/events (JSON payload)", False, "#0F766E")
    s += """
  <rect x="865" y="498" width="420" height="88" rx="4" fill="none" stroke="#D97706" stroke-width="1.3" stroke-dasharray="4,3"/>
  <rect x="870" y="491" width="128" height="16" rx="3" fill="#FFFFFF"/>
  <text x="874" y="503" class="small" font-weight="700" fill="#B45309">[alt: Pydantic valid]</text>"""
    s += msg(931, 1199, 530, "12. INSERT INTO events (attendees=1)", False, "#B45309")
    s += msg(1199, 931, 552, "13. Commit OK", True, "#0F766E")
    s += '<line x1="865" y1="560" x2="1285" y2="560" stroke="#D97706" stroke-width="1" stroke-dasharray="4,3"/>'
    s += '<rect x="870" y="564" width="335" height="16" rx="3" fill="#FFFFFF"/>'
    s += '<text x="874" y="576" class="small" font-weight="700" fill="#DC2626">[else: invalid payload] → 422 Unprocessable Entity</text>'
    s += msg(919, 391, 598, "14. 200 OK EventResponse (id=evt_xxxx)", True, "#0F766E")
    s += msg(379, 135, 616, "15. Save RSVP locally, refresh &amp; toast", True, "#0F172A")

    # Phase C messages
    s += msg(135, 379, 696, "16. Click \"+1 I'm Going\"", False, "#0F172A")
    s += msg(391, 919, 722, "17. POST /api/events/{id}/attend (if new)", False, "#6D28D9")
    s += msg(931, 1199, 748, "18. UPDATE events SET attendees = attendees + 1", False, "#B45309")
    s += msg(1199, 931, 768, "19. new_count", True, "#0F766E")
    s += msg(919, 391, 788, "20. 200 OK RSVPResponse", True, "#0F766E")
    s += msg(379, 135, 808, "21. Update badge to ✓ Attending + Toast", True, "#0F172A")

    return wrap_html(s, 1600, 880)


# =====================================================================
# 7. ER DIAGRAM + PHYSICAL SCHEMA (1600x840)
# =====================================================================
def diagram_er():
    cols = [
        ("PK", "id", "TEXT", "Primary Key (evt_xxxxxxxx)"),
        ("NN", "title", "TEXT", "Activity title (2–120 chars)"),
        ("", "description", "TEXT", "Optional details (≤ 500 chars)"),
        ("IX", "category", "TEXT NOT NULL", "Indexed via idx_events_category"),
        ("NN", "emoji", "TEXT", "Category marker glyph"),
        ("IX", "latitude", "REAL NOT NULL", "Indexed (idx_events_lat_lng)"),
        ("IX", "longitude", "REAL NOT NULL", "Indexed (idx_events_lat_lng)"),
        ("NN", "location_name", "TEXT", "Landmark / spot name"),
        ("NN", "starts_at", "TEXT", "ISO-8601 start timestamp"),
        ("NN", "ends_at", "TEXT", "ISO-8601 end timestamp"),
        ("", "attendees", "INTEGER DEFAULT 1", "Atomic RSVP counter"),
        ("", "creator_name", "TEXT", "Default: 'Local Neighbor'"),
        ("", "tags", "TEXT", "Default: ''"),
        ("NN", "created_at", "TEXT", "ISO-8601 creation time"),
    ]
    rows_svg = ""
    y = 200
    for key, name, typ, note in cols:
        bg = "#F8FAFC" if cols.index((key, name, typ, note)) % 2 == 0 else "#FFFFFF"
        kcolor = "#B45309" if key == "PK" else ("#1D4ED8" if key == "IX" else ("#475569" if key == "NN" else "#94A3B8"))
        kbg = "#FEF3C7" if key == "PK" else ("#DBEAFE" if key == "IX" else ("#E2E8F0" if key == "NN" else "transparent"))
        kbox = f'<rect x="64" y="{y-14}" width="32" height="19" rx="4" fill="{kbg}"/><text x="80" y="{y}" text-anchor="middle" class="badge" fill="{kcolor}">{key}</text>' if key else ""
        rows_svg += f"""
  <rect x="52" y="{y-20}" width="696" height="31" fill="{bg}"/>
  {kbox}
  <text x="112" y="{y}" class="small mono" font-weight="700" fill="#0F172A">{name}</text>
  <text x="275" y="{y}" class="small mono" fill="#1E40AF">{typ}</text>
  <text x="458" y="{y}" class="small" fill="#475569">{note}</text>"""
        y += 31

    s = f"""
  <text x="40" y="42" class="title">Database Design &amp; ER Diagram — NearNow</text>
  <text x="40" y="64" class="subtitle">Left: Actual Implemented SQLite Schema (data/nearnow.db)   •   Right: Conceptual Normalized Schema (Proposed v2)</text>

  <!-- LEFT: IMPLEMENTED SCHEMA -->
  <rect x="30" y="90" width="740" height="718" rx="14" fill="#EFF6FF" stroke="#1E40AF" stroke-width="2.2"/>
  <rect x="30" y="90" width="740" height="38" rx="14" fill="#1E40AF"/>
  <rect x="30" y="112" width="740" height="16" fill="#1E40AF"/>
  <text x="400" y="115" text-anchor="middle" class="layer-title" fill="#FFFFFF">✓ IMPLEMENTED PHYSICAL SCHEMA  (SQLite 3 — Single Table)</text>

  <g filter="url(#shadow)">
    <rect x="52" y="146" width="696" height="474" rx="10" fill="#FFFFFF" stroke="#0F172A" stroke-width="2"/>
    <rect x="52" y="146" width="696" height="34" rx="10" fill="#0F172A"/>
    <rect x="52" y="168" width="696" height="12" fill="#0F172A"/>
    <text x="400" y="168" text-anchor="middle" class="box-title" fill="#FFFFFF">ENTITY: EVENTS  (data/nearnow.db • 49 active rows)</text>
    {rows_svg}
  </g>

  <!-- Indexes card -->
  <rect x="52" y="638" width="696" height="90" rx="10" fill="#FFFFFF" stroke="#2563EB" stroke-width="1.6"/>
  <text x="72" y="662" class="label" fill="#1E40AF">Database Indexes &amp; Foreign Key Status</text>
  <text x="72" y="683" class="small mono">• PRIMARY KEY (id)               — sqlite_autoindex_events_1 (UNIQUE)</text>
  <text x="72" y="700" class="small mono">• idx_events_lat_lng             — ON events(latitude, longitude)</text>
  <text x="72" y="717" class="small mono">• idx_events_category            — ON events(category)</text>

  <rect x="52" y="740" width="696" height="48" rx="8" fill="#FEF3C7" stroke="#F59E0B"/>
  <text x="400" y="761" text-anchor="middle" class="small" font-weight="700" fill="#92400E">No Foreign Keys in MVP (Denormalized Single-Table Design)</text>
  <text x="400" y="777" text-anchor="middle" class="small" fill="#78350F">Lightweight zero-join queries; RSVP dedup handled via browser localStorage.</text>

  <!-- RIGHT: CONCEPTUAL PROPOSED v2 NORMALIZED ER DIAGRAM -->
  <rect x="810" y="90" width="760" height="718" rx="14" fill="#F8FAFC" stroke="#64748B" stroke-width="2" stroke-dasharray="8,5"/>
  <rect x="810" y="90" width="760" height="38" rx="14" fill="#475569"/>
  <rect x="810" y="112" width="760" height="16" fill="#475569"/>
  <text x="1190" y="115" text-anchor="middle" class="layer-title" fill="#FFFFFF">CONCEPTUAL NORMALIZED ER  (Proposed Future v2 — Not Yet Built)</text>

  <!-- Entity: USERS -->
  <g filter="url(#shadow)">
    <rect x="845" y="175" width="215" height="135" rx="8" fill="#FFFFFF" stroke="#0F766E" stroke-width="2"/>
    <rect x="845" y="175" width="215" height="30" rx="8" fill="#0F766E"/>
    <text x="952" y="195" text-anchor="middle" class="label" fill="#FFFFFF">USERS</text>
    <text x="860" y="226" class="small mono">PK  user_id (UUID)</text>
    <text x="860" y="246" class="small mono">    display_name</text>
    <text x="860" y="266" class="small mono">    email (UNIQUE)</text>
    <text x="860" y="286" class="small mono">    role / password_hash</text>
  </g>

  <!-- Entity: CATEGORIES -->
  <g filter="url(#shadow)">
    <rect x="1320" y="175" width="215" height="120" rx="8" fill="#FFFFFF" stroke="#7C3AED" stroke-width="2"/>
    <rect x="1320" y="175" width="215" height="30" rx="8" fill="#7C3AED"/>
    <text x="1427" y="195" text-anchor="middle" class="label" fill="#FFFFFF">CATEGORIES</text>
    <text x="1335" y="226" class="small mono">PK  category_id</text>
    <text x="1335" y="246" class="small mono">    name</text>
    <text x="1335" y="266" class="small mono">    emoji / pin_color</text>
  </g>

  <!-- Entity: EVENTS (Normalized) -->
  <g filter="url(#shadow)">
    <rect x="1075" y="385" width="235" height="165" rx="8" fill="#FFFFFF" stroke="#1E40AF" stroke-width="2"/>
    <rect x="1075" y="385" width="235" height="30" rx="8" fill="#1E40AF"/>
    <text x="1192" y="405" text-anchor="middle" class="label" fill="#FFFFFF">EVENTS</text>
    <text x="1090" y="436" class="small mono">PK  id (TEXT)</text>
    <text x="1090" y="456" class="small mono">FK  creator_id → USERS</text>
    <text x="1090" y="476" class="small mono">FK  category_id → CAT</text>
    <text x="1090" y="496" class="small mono">    title, description</text>
    <text x="1090" y="516" class="small mono">    geom (PostGIS Point)</text>
    <text x="1090" y="536" class="small mono">    starts_at, ends_at</text>
  </g>

  <!-- Entity: RSVPS -->
  <g filter="url(#shadow)">
    <rect x="845" y="590" width="215" height="125" rx="8" fill="#FFFFFF" stroke="#D97706" stroke-width="2"/>
    <rect x="845" y="590" width="215" height="30" rx="8" fill="#D97706"/>
    <text x="952" y="610" text-anchor="middle" class="label" fill="#FFFFFF">RSVPS (Join Table)</text>
    <text x="860" y="641" class="small mono">PK  rsvp_id</text>
    <text x="860" y="661" class="small mono">FK  user_id → USERS</text>
    <text x="860" y="681" class="small mono">FK  event_id → EVENTS</text>
    <text x="860" y="701" class="small mono">    created_at</text>
  </g>

  <!-- Relationship Diamonds -->
  <polygon points="1075,305 1135,335 1075,365 1015,335" fill="#ECFDF5" stroke="#0F766E" stroke-width="1.8"/>
  <text x="1075" y="339" text-anchor="middle" class="small" font-weight="700" fill="#065F46">creates</text>

  <polygon points="1310,305 1375,335 1310,365 1245,335" fill="#F5F3FF" stroke="#7C3AED" stroke-width="1.8"/>
  <text x="1310" y="339" text-anchor="middle" class="small" font-weight="700" fill="#5B21B6">classifies</text>

  <line x1="952" y1="310" x2="1015" y2="335" stroke="#0F766E" stroke-width="2"/>
  <line x1="1075" y1="365" x2="1125" y2="385" stroke="#0F766E" stroke-width="2"/>
  <text x="980" y="316" class="small" font-weight="700" fill="#0F766E">1</text>
  <text x="1116" y="376" class="small" font-weight="700" fill="#0F766E">N</text>

  <line x1="1427" y1="295" x2="1375" y2="335" stroke="#7C3AED" stroke-width="2"/>
  <line x1="1310" y1="365" x2="1265" y2="385" stroke="#7C3AED" stroke-width="2"/>
  <text x="1410" y="325" class="small" font-weight="700" fill="#7C3AED">1</text>
  <text x="1285" y="375" class="small" font-weight="700" fill="#7C3AED">N</text>

  <!-- USERS 1 -- N RSVPS -->
  <line x1="910" y1="310" x2="910" y2="590" stroke="#D97706" stroke-width="2"/>
  <text x="895" y="330" class="small" font-weight="700" fill="#B45309">1</text>
  <text x="895" y="578" class="small" font-weight="700" fill="#B45309">N</text>

  <!-- EVENTS 1 -- N RSVPS -->
  <path d="M1192,550 L1192,652 L1060,652" fill="none" stroke="#D97706" stroke-width="2"/>
  <text x="1202" y="570" class="small" font-weight="700" fill="#B45309">1</text>
  <text x="1072" y="644" class="small" font-weight="700" fill="#B45309">N</text>

  <!-- Proposed benefits note -->
  <rect x="845" y="738" width="690" height="50" rx="8" fill="#FFFFFF" stroke="#94A3B8"/>
  <text x="1190" y="759" text-anchor="middle" class="small" font-weight="700" fill="#334155">Proposed Migration Path: SQLite → PostgreSQL + PostGIS (GiST Spatial Index)</text>
  <text x="1190" y="775" text-anchor="middle" class="small" fill="#475569">Adds JWT auth, unique (user_id, event_id) RSVP constraint, and event moderation/expiration jobs.</text>
"""
    return wrap_html(s, 1600, 840)


# =====================================================================
# 8. APPLICATION WORKFLOW FLOWCHART (1600x820)
# =====================================================================
def diagram_workflow():
    def node(x, y, w, h, step, title, sub, col="#1E40AF", fill="#FFFFFF"):
        return f"""
  <g filter="url(#shadow)">
    <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{col}" stroke-width="2.2"/>
    <circle cx="{x+24}" cy="{y+h/2}" r="14" fill="{col}"/>
    <text x="{x+24}" y="{y+h/2+4}" text-anchor="middle" class="badge" fill="#FFFFFF">{step}</text>
    <text x="{x+48}" y="{y+h/2-4}" class="label" fill="#0F172A">{title}</text>
    <text x="{x+48}" y="{y+h/2+13}" class="small" fill="#475569">{sub}</text>
  </g>"""

    s = """
  <text x="40" y="42" class="title">Application Workflow Flowchart — End-to-End Execution</text>
  <text x="40" y="64" class="subtitle">From Launch (python run.py) to Interactive Spatial Discovery, Pop-up Publishing &amp; Live RSVP</text>

  <!-- Row labels -->
  <rect x="28" y="96" width="1544" height="170" rx="12" fill="#F1F5F9" stroke="#CBD5E1"/>
  <text x="48" y="120" class="layer-title" fill="#0F172A">PHASE 1 — BOOTSTRAP &amp; INITIALIZATION</text>

  <rect x="28" y="294" width="1544" height="186" rx="12" fill="#EFF6FF" stroke="#93C5FD"/>
  <text x="48" y="318" class="layer-title" fill="#1E40AF">PHASE 2 — DISCOVERY &amp; SYNCHRONIZED RENDERING</text>

  <rect x="28" y="508" width="1544" height="270" rx="12" fill="#F0FDF4" stroke="#86EFAC"/>
  <text x="48" y="532" class="layer-title" fill="#0F766E">PHASE 3 — USER INTERACTION &amp; STATE MUTATION</text>
"""
    # Phase 1
    s += node(52, 146, 260, 82, "1", "Execute run.py", "UTF-8 console &amp; deps check", "#0F172A")
    s += node(358, 146, 260, 82, "2", "Auto Port Detection", "Scan 8000→8014 (found 8001)", "#1E40AF")
    s += node(664, 146, 275, 82, "3", "FastAPI Startup Hook", "init_db() + Haversine UDF", "#0F766E")
    s += node(985, 146, 275, 82, "4", "Seed Bengaluru Hubs", "If &lt; 45 rows → seed 8×6", "#B45309")
    s += node(1306, 146, 240, 82, "5", "Open Browser SPA", "http://127.0.0.1:{port}", "#6D28D9")

    # Phase 2
    s += node(52, 352, 275, 82, "6", "Init Leaflet + State", "Default: Indiranagar (2 km)", "#1E40AF")
    s += node(373, 352, 275, 82, "7", "Fetch OSM Map Tiles", "Free raster tiles + ring", "#0284C7")
    s += node(694, 352, 285, 82, "8", "GET /api/events", "SQLite Haversine filter", "#0F766E")
    s += node(1025, 352, 265, 82, "9", "Lifecycle &amp; Ranking", "Status badges + dist sort", "#D97706")
    s += node(1336, 352, 210, 82, "10", "Render Map + Feed", "Pins, glow &amp; live dot", "#2563EB")

    # Phase 3 (4 parallel action tracks)
    s += node(52, 560, 345, 76, "A", "Filter / Hub / GPS / Radius", "Click hub, map, 1–10 km, or 200ms search", "#1E40AF")
    s += node(434, 560, 345, 76, "B", "Bi-Directional Map Sync", "Card ↔ Pin flyTo() + active highlight", "#0284C7")
    s += node(816, 560, 355, 76, "C", "Publish Pop-up (Modal)", "POST /api/events → Pydantic → INSERT", "#0F766E")
    s += node(1208, 560, 338, 76, "D", "RSVP (\"I'm Going\" +1)", "localStorage guard → UPDATE +1", "#7C3AED")

    # Phase 3 Outcome Bar
    s += """
  <g filter="url(#shadow)">
    <rect x="330" y="688" width="940" height="62" rx="14" fill="#0F172A"/>
    <text x="800" y="715" text-anchor="middle" class="box-title" fill="#FFFFFF">Real-Time Updated Discovery View + Toast Feedback</text>
    <text x="800" y="736" text-anchor="middle" class="small" fill="#93C5FD">Re-fetches /api/events after state mutations • Persists events in SQLite • Tracks RSVP locally</text>
  </g>
"""
    # Connectors Phase 1
    for x1, x2 in [(312, 356), (618, 662), (939, 983), (1260, 1304)]:
        s += f'<line x1="{x1}" y1="187" x2="{x2}" y2="187" stroke="#0F172A" stroke-width="2.4" marker-end="url(#arr-navy)"/>'
    # Phase 1 -> Phase 2
    s += '<path d="M1426,228 L1426,280 L190,280 L190,350" fill="none" stroke="#1E40AF" stroke-width="2.4" marker-end="url(#arr-blue)"/>'
    # Connectors Phase 2
    for x1, x2 in [(327, 371), (648, 692), (979, 1023), (1290, 1334)]:
        s += f'<line x1="{x1}" y1="393" x2="{x2}" y2="393" stroke="#1E40AF" stroke-width="2.4" marker-end="url(#arr-blue)"/>'
    # Phase 2 -> Phase 3 tracks
    for tx in [224, 606, 993, 1377]:
        s += f'<path d="M1441,434 L1441,492 L{tx},492 L{tx},558" fill="none" stroke="#0F766E" stroke-width="2" marker-end="url(#arr-teal)"/>'
    # Phase 3 tracks -> Outcome bar
    for tx, ox in [(224, 480), (606, 680), (993, 920), (1377, 1120)]:
        s += f'<path d="M{tx},636 L{tx},665 L{ox},665 L{ox},686" fill="none" stroke="#0F172A" stroke-width="2" marker-end="url(#arr-navy)"/>'
    # Loop-back from A/C -> GET /api/events
    s += '<path d="M330,719 L36,719 L36,393 L50,393" fill="none" stroke="#2563EB" stroke-width="2" stroke-dasharray="6,4" marker-end="url(#arr-blue)"/>'
    s += '<text x="165" y="710" text-anchor="middle" class="flow-label">Loop on next action</text>'
    return wrap_html(s, 1600, 820)


# =====================================================================
# 9. MEASURED API BENCHMARK CHART (1280x620)
# =====================================================================
def diagram_benchmark():
    data = [
        ("GET /docs", 1.84, "1.0 KB", "#64748B"),
        ("GET /api/categories", 3.39, "0.5 KB", "#7C3AED"),
        ("GET /api/events (live_music)", 4.89, "6 events", "#EC4899"),
        ("GET /api/events (2 km)", 5.48, "6 events", "#2563EB"),
        ("GET /api/events (5 km)", 5.62, "11 events", "#0284C7"),
        ("GET /api/events (10 km)", 7.88, "42 events", "#0D9488"),
        ("GET / (index.html)", 19.34, "22.5 KB", "#0F172A"),
    ]
    max_val = 22.0
    s = """
  <text x="36" y="42" class="title" font-size="22">Measured Localhost API Response Times (ms)</text>
  <text x="36" y="64" class="subtitle" font-size="13">Average of 5 sequential HTTP requests to http://127.0.0.1:8001 (49 active SQLite events, Python 3.14)</text>
"""
    # Grid lines
    left, right, top = 310, 1140, 108
    width = right - left
    for gv in [0, 5, 10, 15, 20]:
        gx = left + (gv / max_val) * width
        s += f'<line x1="{gx}" y1="{top}" x2="{gx}" y2="545" stroke="#E2E8F0" stroke-width="1.4"/>'
        s += f'<text x="{gx}" y="568" text-anchor="middle" class="small" font-weight="600">{gv} ms</text>'

    y = 128
    for lbl, val, meta, col in data:
        bw = (val / max_val) * width
        s += f'<text x="{left-16}" y="{y+22}" text-anchor="end" class="label mono" font-size="12.5">{lbl}</text>'
        s += f'<rect x="{left}" y="{y}" width="{bw:.1f}" height="34" rx="7" fill="{col}"/>'
        s += f'<text x="{left+bw+10:.1f}" y="{y+22}" class="label" fill="{col}" font-size="13">{val:.2f} ms  <tspan class="small" fill="#64748B">({meta})</tspan></text>'
        y += 60

    s += '<text x="725" y="598" text-anchor="middle" class="small" fill="#475569">Note: Measured locally on Windows 11 loopback (excluding external OpenStreetMap tile latency and WAN RTT).</text>'
    return wrap_html(s, 1280, 620)


DIAGRAMS = [
    ("01_system_architecture", diagram_architecture, 1600, 860),
    ("02_use_case_diagram", diagram_use_case, 1600, 860),
    ("03_activity_diagram", diagram_activity, 1600, 860),
    ("04_dfd_level0", diagram_dfd0, 1600, 820),
    ("05_dfd_level1", diagram_dfd1, 1600, 860),
    ("06_sequence_diagram", diagram_sequence, 1600, 880),
    ("07_er_diagram", diagram_er, 1600, 840),
    ("08_application_workflow", diagram_workflow, 1600, 820),
    ("09_api_benchmark", diagram_benchmark, 1280, 620),
]

def main():
    for name, fn, w, h in DIAGRAMS:
        html_path = HTML_DIR / f"{name}.html"
        png_path = OUT_DIR / f"{name}.png"
        html_path.write_text(fn(), encoding="utf-8")
        cmd = [
            CHROME,
            "--headless=new",
            "--no-sandbox",
            "--disable-gpu",
            f"--user-data-dir={PROFILE}",
            "--force-device-scale-factor=2",
            f"--window-size={w},{h}",
            "--hide-scrollbars",
            f"--screenshot={png_path}",
            html_path.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        size = png_path.stat().st_size if png_path.exists() else 0
        print(f"{name}.png -> exit={res.returncode} size={size:,} bytes")

if __name__ == "__main__":
    main()
