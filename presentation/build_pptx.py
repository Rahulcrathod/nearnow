"""
Build a 25-slide editable academic Software Engineering PowerPoint presentation
for NearNow (16:9 widescreen, Dark Navy / White / Blue Accent theme).
Also generates a pixel-matched 25-page HTML file converted to PDF via headless Chrome.
"""
import os
import pathlib
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from pptx.oxml import parse_xml
from PIL import Image

BASE = pathlib.Path(r"C:\Users\Rahul\.gemini\antigravity\scratch\nearnow\presentation")
DIAG = BASE / "diagrams"
SHOT = BASE / "screenshots"
PPTX_OUT = BASE / "NearNow_SE_Presentation.pptx"

# Color Palette: Dark Navy, Clean White, Royal & Sky Blue Accents
NAVY       = RGBColor(0x0B, 0x11, 0x20)   # Deep Navy
NAVY_MID   = RGBColor(0x0F, 0x17, 0x2A)   # Slate Navy
NAVY_LIGHT = RGBColor(0x1E, 0x29, 0x3B)   # Card Navy
BLUE       = RGBColor(0x25, 0x63, 0xEB)   # Royal Blue
BLUE_DARK  = RGBColor(0x1E, 0x40, 0xAF)   # Deep Royal
CYAN       = RGBColor(0x38, 0xBD, 0xF8)   # Sky Blue Accent
INDIGO     = RGBColor(0x4F, 0x46, 0xE5)   # Indigo Accent
TEAL       = RGBColor(0x0D, 0x94, 0x88)   # Teal Accent
EMERALD    = RGBColor(0x10, 0xB9, 0x81)   # Success Green
AMBER      = RGBColor(0xD9, 0x77, 0x06)   # Warning Amber
RED        = RGBColor(0xDC, 0x26, 0x26)   # Error Red
PURPLE     = RGBColor(0x7C, 0x3A, 0xED)   # Purple Accent
BG_LIGHT   = RGBColor(0xF8, 0xFA, 0xFC)   # Slide Canvas
WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
BORDER     = RGBColor(0xCB, 0xD5, 0xE1)
BORDER_LT  = RGBColor(0xE2, 0xE8, 0xF0)
TEXT_DARK  = RGBColor(0x0F, 0x17, 0x2A)
TEXT_BODY  = RGBColor(0x33, 0x41, 0x55)
TEXT_MUTED = RGBColor(0x64, 0x74, 0x8B)
BLUE_TINT  = RGBColor(0xEF, 0xF6, 0xFF)
TEAL_TINT  = RGBColor(0xF0, 0xFD, 0xFA)
AMBER_TINT = RGBColor(0xFF, 0xFB, 0xEB)
RED_TINT   = RGBColor(0xFE, 0xF2, 0xF2)
PURP_TINT  = RGBColor(0xF5, 0xF3, 0xFF)

FONT_MAIN = "Segoe UI"
FONT_MONO = "Consolas"
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
TOTAL_SLIDES = 25

prs = Presentation()
prs.slide_width = SLIDE_W
prs.slide_height = SLIDE_H
BLANK = prs.slide_layouts[6]


def add_transition(slide):
    """Add subtle PowerPoint fade transition."""
    trans = parse_xml('<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="med"><p:fade/></p:transition>')
    slide._element.append(trans)


def set_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill_color=WHITE, border_color=None, border_pt=1.0, radius=False, shadow=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius:
        try:
            shp.adjustments[0] = 0.06
        except Exception:
            pass
    if fill_color is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill_color
    if border_color is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(border_pt)
    if not shadow:
        shp.shadow.inherit = False
    return shp


def add_text(slide, x, y, w, h, text, size=14, color=TEXT_DARK, bold=False, italic=False,
             align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, font=FONT_MAIN, line_spacing=1.18):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.03)
    tf.margin_right = Inches(0.03)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    r = p.add_run()
    r.text = text
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, size=12.5, color=TEXT_BODY, bullet_color=BLUE,
                prefix_color=None, space_after=6, line_spacing=1.18):
    """items: list of str OR tuple (bold_prefix, rest)."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        rb = p.add_run()
        rb.text = "▸ "
        rb.font.name = FONT_MAIN
        rb.font.size = Pt(size)
        rb.font.bold = True
        rb.font.color.rgb = bullet_color
        if isinstance(item, tuple):
            rp = p.add_run()
            rp.text = item[0] + " "
            rp.font.name = FONT_MAIN
            rp.font.size = Pt(size)
            rp.font.bold = True
            rp.font.color.rgb = prefix_color if prefix_color is not None else TEXT_DARK
            rr = p.add_run()
            rr.text = item[1]
            rr.font.name = FONT_MAIN
            rr.font.size = Pt(size)
            rr.font.color.rgb = color
        else:
            rr = p.add_run()
            rr.text = item
            rr.font.name = FONT_MAIN
            rr.font.size = Pt(size)
            rr.font.color.rgb = color
    return tb


def add_pic_fit(slide, path, x, y, max_w, max_h, border=True):
    """Place an image preserving aspect ratio centered inside (x, y, max_w, max_h)."""
    p = pathlib.Path(path)
    with Image.open(p) as im:
        iw, ih = im.size
    ratio = iw / ih
    box_ratio = max_w / max_h
    if ratio > box_ratio:
        fw = max_w
        fh = max_w / ratio
    else:
        fh = max_h
        fw = max_h * ratio
    px = x + (max_w - fw) / 2
    py = y + (max_h - fh) / 2
    if border:
        add_rect(slide, px - 0.03, py - 0.03, fw + 0.06, fh + 0.06, WHITE, BORDER, 1.0)
    slide.shapes.add_picture(str(p), Inches(px), Inches(py), Inches(fw), Inches(fh))
    return px, py, fw, fh


def add_chrome(slide, num, section, title, subtitle=""):
    """Standard academic header, subtle accent line, footer & slide number."""
    set_bg(slide, BG_LIGHT)
    # Top slim accent bar
    add_rect(slide, 0, 0, 13.333, 0.08, BLUE)
    add_rect(slide, 0, 0, 3.6, 0.08, NAVY)
    # Header white band
    add_rect(slide, 0, 0.08, 13.333, 0.94, WHITE, BORDER_LT, 0.75)
    # Section pill
    add_rect(slide, 0.45, 0.22, 1.95, 0.26, BLUE_TINT, CYAN, 0.75, radius=True)
    add_text(slide, 0.45, 0.22, 1.95, 0.26, section.upper(), size=8.5, color=BLUE_DARK, bold=True,
             align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    # Slide Title
    add_text(slide, 0.45, 0.50, 11.4, 0.44, title, size=22, color=NAVY, bold=True, valign=MSO_ANCHOR.MIDDLE)
    if subtitle:
        add_text(slide, 2.55, 0.22, 9.8, 0.26, subtitle, size=10.5, color=TEXT_MUTED, valign=MSO_ANCHOR.MIDDLE)
    # Footer bar
    add_rect(slide, 0, 7.12, 13.333, 0.38, NAVY_MID)
    add_text(slide, 0.45, 7.12, 6.5, 0.38, "NearNow — What's Happening Around Me?  |  Software Engineering Project Presentation",
             size=9, color=RGBColor(0xCB, 0xD5, 0xE1), valign=MSO_ANCHOR.MIDDLE)
    add_text(slide, 9.5, 7.12, 2.8, 0.38, "Department of CSE / ISE",
             size=9, color=RGBColor(0x94, 0xA3, 0xB8), align=PP_ALIGN.RIGHT, valign=MSO_ANCHOR.MIDDLE)
    add_rect(slide, 12.42, 7.18, 0.58, 0.26, BLUE, radius=True)
    add_text(slide, 12.42, 7.18, 0.58, 0.26, f"{num:02d}/{TOTAL_SLIDES}",
             size=8.5, color=WHITE, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_transition(slide)


def add_card(slide, x, y, w, h, title, accent=BLUE, fill=WHITE, title_size=13.5, body_fn=None):
    add_rect(slide, x, y, w, h, fill, BORDER, 0.9, radius=True)
    add_rect(slide, x, y, w, 0.07, accent)
    add_text(slide, x + 0.18, y + 0.14, w - 0.36, 0.34, title, size=title_size, color=NAVY, bold=True,
             valign=MSO_ANCHOR.MIDDLE)
    if body_fn:
        body_fn(x + 0.18, y + 0.52, w - 0.36, h - 0.64)


def add_table(slide, x, y, w, h, headers, rows, col_widths, header_bg=NAVY_MID, font_size=10.5, status_col=None):
    nrows = len(rows) + 1
    ncols = len(headers)
    tbl_shape = slide.shapes.add_table(nrows, ncols, Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = tbl_shape.table
    for ci, cw in enumerate(col_widths):
        tbl.columns[ci].width = Inches(cw)
    # Header row
    for ci, htext in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = header_bg
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.08)
        cell.margin_right = Inches(0.06)
        p = cell.text_frame.paragraphs[0]
        r = p.add_run()
        r.text = htext
        r.font.name = FONT_MAIN
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = WHITE
    # Data rows
    for ri, rdata in enumerate(rows):
        bg = WHITE if ri % 2 == 0 else RGBColor(0xF1, 0xF5, 0xF9)
        for ci, val in enumerate(rdata):
            cell = tbl.cell(ri + 1, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            p = cell.text_frame.paragraphs[0]
            p.line_spacing = 1.12
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT_MAIN
            r.font.size = Pt(font_size - 0.5)
            if status_col is not None and ci == status_col:
                r.font.bold = True
                if "PASS" in str(val):
                    r.font.color.rgb = TEAL
                elif "PROPOSED" in str(val) or "PENDING" in str(val):
                    r.font.color.rgb = AMBER
                else:
                    r.font.color.rgb = TEXT_DARK
            else:
                r.font.bold = (ci == 0)
                r.font.color.rgb = TEXT_DARK if ci == 0 else TEXT_BODY
    return tbl_shape


# =====================================================================
# SLIDE 1 — TITLE SLIDE
# =====================================================================
s1 = prs.slides.add_slide(BLANK)
set_bg(s1, NAVY)
# Decorative geometric accents
add_rect(s1, 0, 0, 0.18, 7.5, BLUE)
add_rect(s1, 8.95, 0, 4.383, 7.5, NAVY_MID)
add_rect(s1, 8.95, 0, 0.04, 7.5, CYAN)
# Subtle glow accent pill
add_rect(s1, 0.72, 1.05, 3.65, 0.36, RGBColor(0x1E, 0x3A, 0x8A), CYAN, 1.0, radius=True)
add_text(s1, 0.72, 1.05, 3.65, 0.36, "SOFTWARE ENGINEERING PROJECT REVIEW", size=10, color=CYAN, bold=True,
         align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
# Main Title
add_text(s1, 0.72, 1.68, 7.9, 1.15, "NearNow", size=56, color=WHITE, bold=True)
add_text(s1, 0.72, 2.75, 7.9, 0.80, "What's Happening Around Me? — Bengaluru Edition", size=24, color=CYAN, bold=True)
add_text(s1, 0.72, 3.55, 7.7, 0.90,
         "A real-time, location-based web discovery platform for temporary, spontaneous, and hyper-local community activities — powered by FastAPI, SQLite Haversine geospatial queries, and OpenStreetMap.",
         size=13.5, color=RGBColor(0xCB, 0xD5, 0xE1), line_spacing=1.3)
# Accent divider
add_rect(s1, 0.72, 4.62, 1.8, 0.06, CYAN)
# Presenter metadata block (editable placeholders)
meta = [
    ("Presented by:", "[Student Name]   |   USN: [USN]"),
    ("Department & College:", "[Department of Computer Science & Engineering, College Name]"),
    ("Guided by:", "[Guide Name, Designation]"),
    ("Academic Year:", "2026 – 2027   |   Repository: github.com/Rahulcrathod/nearnow"),
]
my = 4.92
for k, v in meta:
    add_text(s1, 0.72, my, 2.05, 0.30, k, size=11.5, color=CYAN, bold=True)
    add_text(s1, 2.78, my, 5.9, 0.30, v, size=11.5, color=WHITE)
    my += 0.38
# Right panel: Genuine live dashboard preview + badge stats
add_text(s1, 9.25, 1.18, 3.8, 0.34, "LIVE APPLICATION PREVIEW", size=10.5, color=CYAN, bold=True, align=PP_ALIGN.CENTER)
add_rect(s1, 9.21, 1.54, 3.90, 2.38, NAVY_LIGHT, CYAN, 1.2, radius=False)
add_pic_fit(s1, SHOT / "01_dashboard.png", 9.25, 1.58, 3.82, 2.30, border=False)
add_rect(s1, 9.25, 4.55, 3.82, 1.95, NAVY_LIGHT, RGBColor(0x33, 0x41, 0x55), 1.0, radius=True)
stats_s1 = [("8", "Bengaluru Hubs"), ("7", "Activity Categories"), ("<8 ms", "API Spatial Query"), ("5/5", "Unit Tests Passing")]
for idx, (big, lbl) in enumerate(stats_s1):
    cx = 9.35 + (idx % 2) * 1.85
    cy = 4.72 + (idx // 2) * 0.88
    add_text(s1, cx, cy, 1.7, 0.44, big, size=24, color=CYAN, bold=True, align=PP_ALIGN.CENTER)
    add_text(s1, cx, cy + 0.43, 1.7, 0.28, lbl, size=9.5, color=RGBColor(0xCB, 0xD5, 0xE1), align=PP_ALIGN.CENTER)
add_transition(s1)


# =====================================================================
# SLIDE 2 — INTRODUCTION
# =====================================================================
s2 = prs.slides.add_slide(BLANK)
add_chrome(s2, 2, "01 • Overview", "Introduction", "Background, Scope & Relevance of NearNow")

add_card(s2, 0.45, 1.25, 4.0, 4.05, "Project Overview", BLUE, body_fn=lambda x, y, w, h: add_bullets(s2, x, y, w, h, [
    ("NearNow", "is a real-time, location-based discovery web application for temporary and pop-up activities."),
    ("Focus:", "Acoustic jams, pickup sports, flea markets, art showcases, college fests, food trucks, and meetups."),
    ("Spatial Core:", "Displays activities within a user-selected radius (1, 2, 5, or 10 km) sorted by status and distance."),
    ("Zero Cost:", "Uses Leaflet.js and free OpenStreetMap tiles — zero API keys or billing accounts."),
], size=12))

add_card(s2, 4.66, 1.25, 4.0, 4.05, "Background & Motivation", TEAL, body_fn=lambda x, y, w, h: add_bullets(s2, x, y, w, h, [
    ("Urban Dynamism:", "Cities like Bengaluru host dozens of spontaneous happenings every single evening."),
    ("Static Map Bias:", "Google Maps and Yelp index permanent brick-and-mortar businesses, not 2-hour pop-ups."),
    ("Time Sensitivity:", "Most local events vanish within hours; discovering them after they end defeats their value."),
    ("Community Gap:", "Students, indie artists, and local clubs lack an instant map pin board."),
], size=12, bullet_color=TEAL))

add_card(s2, 8.87, 1.25, 4.0, 4.05, "Importance of Proposed System", INDIGO, body_fn=lambda x, y, w, h: add_bullets(s2, x, y, w, h, [
    ("Hyper-Local Reach:", "Connects residents to activities occurring within walking or short-commute distance."),
    ("Live Awareness:", "Countdown badges (e.g., Ends in 1h 18m) drive immediate, actionable attendance."),
    ("Inclusive Access:", "Open web interface with zero registration friction for exploring events."),
    ("Academic Value:", "Demonstrates REST API design, spatial trigonometry in SQL, and bi-directional map sync."),
], size=12, bullet_color=INDIGO))

# Bottom metric banner
add_rect(s2, 0.45, 5.56, 12.42, 1.25, NAVY_MID, radius=True)
kpis = [
    ("49 Live Events", "Pre-seeded across Bengaluru"),
    ("8 Key Hubs", "Indiranagar to Whitefield"),
    ("7 Categories", "Music, Sports, Food, Art & more"),
    ("100% Open Maps", "OpenStreetMap + Local Leaflet"),
]
for i, (head, sub) in enumerate(kpis):
    kx = 0.65 + i * 3.05
    add_text(s2, kx, 5.76, 2.8, 0.42, head, size=19, color=CYAN, bold=True, align=PP_ALIGN.CENTER)
    add_text(s2, kx, 6.22, 2.8, 0.34, sub, size=11, color=RGBColor(0xCB, 0xD5, 0xE1), align=PP_ALIGN.CENTER)
    if i < 3:
        add_rect(s2, kx + 2.92, 5.82, 0.02, 0.72, RGBColor(0x33, 0x41, 0x55))


# =====================================================================
# SLIDE 3 — PROBLEM STATEMENT
# =====================================================================
s3 = prs.slides.add_slide(BLANK)
add_chrome(s3, 3, "01 • Overview", "Problem Statement", "Why Temporary Local Discovery Remains Broken")

# Top callout statement
add_rect(s3, 0.45, 1.25, 12.42, 1.15, NAVY_MID, BLUE, 1.5, radius=True)
add_text(s3, 0.75, 1.40, 11.8, 0.85,
         "\"Residents and students frequently miss spontaneous, time-limited local activities happening just 1–2 km away because existing digital platforms index permanent businesses, scatter event information across closed social channels, and lack unified real-time spatial + temporal filtering.\"",
         size=15, color=WHITE, italic=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.28)

add_card(s3, 0.45, 2.68, 4.0, 4.05, "Existing Problems", RED, body_fn=lambda x, y, w, h: add_bullets(s3, x, y, w, h, [
    ("Information Silos:", "Events are buried in WhatsApp groups, Instagram Stories, and campus notice boards."),
    ("No Geo-Proximity:", "Social feeds sort by algorithm or upload time — not by physical distance from the user."),
    ("Expired Listings:", "Stale posters remain visible long after the event has ended, causing frustration."),
    ("Poor Visibility:", "Small buskers, turf games, and student clubs cannot afford ads or ticketing fees."),
], size=12, bullet_color=RED))

add_card(s3, 4.66, 2.68, 4.0, 4.05, "Limitations of Current Tools", AMBER, body_fn=lambda x, y, w, h: add_bullets(s3, x, y, w, h, [
    ("Static Map Platforms:", "Google Maps & Yelp optimize for permanent shops with fixed street addresses."),
    ("Ticketing Overhead:", "Eventbrite / BookMyShow target large ticketed venues, not casual 2-hour meetups."),
    ("API Billing Barriers:", "Commercial map SDKs require credit cards, API keys, and strict request quotas."),
    ("Fragmented UX:", "Users juggle 3–4 separate apps just to check what is happening nearby tonight."),
], size=12, bullet_color=AMBER))

add_card(s3, 8.87, 2.68, 4.0, 4.05, "Why NearNow Is Required", TEAL, body_fn=lambda x, y, w, h: add_bullets(s3, x, y, w, h, [
    ("Two Questions, One Map:", "Answers \"What is near me?\" and \"Is it live right now?\" simultaneously."),
    ("Ephemeral First:", "Every activity carries start/end timestamps and live countdown indicators."),
    ("Instant Publishing:", "Any organizer can pin a pop-up in under 30 seconds via a clean modal form."),
    ("Lightweight & Open:", "Runs locally or on free cloud tiers with zero external map API keys."),
], size=12, bullet_color=TEAL))


# =====================================================================
# SLIDE 4 — OBJECTIVES
# =====================================================================
s4 = prs.slides.add_slide(BLANK)
add_chrome(s4, 4, "01 • Overview", "Project Objectives", "Primary Goal, Secondary Objectives & Expected Outcomes")

add_rect(s4, 0.45, 1.25, 12.42, 1.05, BLUE_TINT, BLUE, 1.4, radius=True)
add_rect(s4, 0.65, 1.48, 1.85, 0.56, BLUE, radius=True)
add_text(s4, 0.65, 1.48, 1.85, 0.56, "PRIMARY\nOBJECTIVE", size=10, color=WHITE, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
add_text(s4, 2.72, 1.38, 9.9, 0.78,
         "Design and implement a full-stack, location-based web application (NearNow) that enables users to discover, filter, publish, and RSVP to temporary hyper-local activities on an interactive map in real time using Haversine proximity computation.",
         size=14, color=NAVY, bold=True, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.22)

add_card(s4, 0.45, 2.58, 6.08, 4.18, "Secondary Objectives", INDIGO, body_fn=lambda x, y, w, h: add_bullets(s4, x, y, w, h, [
    ("Geospatial Querying:", "Embed the great-circle Haversine formula inside SQLite for radius queries (1–10 km; API 0.1–50 km)."),
    ("Temporal Lifecycle Engine:", "Classify events as ongoing, starting_soon, later_today, tomorrow, upcoming, or ended."),
    ("Zero-Key Interactive Mapping:", "Bundle Leaflet.js locally and render free OpenStreetMap raster tiles."),
    ("Bi-Directional UI Sync:", "Keep map pins, popups, and sorted event cards synchronized during navigation."),
    ("Crowdsourced Publishing & RSVP:", "Support validated event creation (Pydantic) and atomic attendee increment."),
    ("Deployment Readiness:", "Package with Dockerfile, render.yaml, Procfile, and netlify.toml proxy config."),
], size=12, bullet_color=INDIGO, space_after=8))

add_card(s4, 6.79, 2.58, 6.08, 4.18, "Expected Outcomes", TEAL, body_fn=lambda x, y, w, h: add_bullets(s4, x, y, w, h, [
    ("Working Full-Stack MVP:", "Single-command launch (python run.py) opening a live Bengaluru discovery app."),
    ("Fast Local Performance:", "Sub-10 ms average geospatial query response across 49 pre-seeded SQLite rows."),
    ("Clean REST API & Docs:", "Auto-generated OpenAPI 3.1 Swagger interface at /docs exposing all endpoints."),
    ("Automated Verification:", "Passing unittest + TestClient suite verifying math, CRUD, RSVP, and static routes."),
    ("Honest Engineering Docs:", "Complete UML/DFD/ER diagrams matching the actual codebase with clear v2 roadmap."),
    ("Open-Source Portfolio:", "Published on GitHub (Rahulcrathod/nearnow) with reproducible instructions."),
], size=12, bullet_color=TEAL, space_after=8))


# =====================================================================
# SLIDE 5 — EXISTING SYSTEM
# =====================================================================
s5 = prs.slides.add_slide(BLANK)
add_chrome(s5, 5, "02 • Analysis", "Existing System", "Current Workflow, Comparison & Key Disadvantages")

# Current workflow strip
add_text(s5, 0.45, 1.22, 12.4, 0.30, "TYPICAL CURRENT USER WORKFLOW", size=10.5, color=BLUE_DARK, bold=True)
steps_ex = [
    ("1", "Check WhatsApp /\nInstagram Stories", RED),
    ("2", "Search Manually on\nGoogle Maps", AMBER),
    ("3", "Browse Ticketing\nApps (Paid Only)", INDIGO),
    ("4", "Verify Time & Spot\nvia Separate DMs", TEXT_MUTED),
    ("5", "Arrive Late or\nMiss Event", RED),
]
for i, (n, lbl, c) in enumerate(steps_ex):
    sx = 0.45 + i * 2.52
    add_rect(s5, sx, 1.56, 2.26, 0.90, WHITE, c, 1.5, radius=True)
    add_rect(s5, sx, 1.56, 0.42, 0.90, c)
    add_text(s5, sx, 1.56, 0.42, 0.90, n, size=14, color=WHITE, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_text(s5, sx + 0.46, 1.62, 1.75, 0.78, lbl, size=10.5, color=TEXT_DARK, bold=True, valign=MSO_ANCHOR.MIDDLE)
    if i < 4:
        add_text(s5, sx + 2.27, 1.80, 0.24, 0.40, "→", size=16, color=TEXT_MUTED, bold=True, align=PP_ALIGN.CENTER)

# Comparison Table
add_table(s5, 0.45, 2.70, 12.42, 2.55,
          ["Criterion", "Google Maps / Yelp", "Instagram / WhatsApp", "Ticketing Apps (e.g., Eventbrite)", "NearNow (Proposed)"],
          [
              ["Primary Target", "Permanent businesses", "Social circles / Stories", "Large ticketed events", "Temporary local pop-ups"],
              ["Radius Spatial Search", "Yes (businesses only)", "No geographic index", "City-level mainly", "Yes (1–10 km Haversine)"],
              ["Live Countdown Timer", "Opening hours only", "None / manual text", "Static start date", "Live ongoing/soon badges"],
              ["Cost to Developers", "API key + billing tier", "Closed ecosystems", "Platform fees / cut", "₹0 (OSM + Local Leaflet)"],
              ["Publishing Friction", "Business verification", "Unstructured post", "Event setup & payout", "30-sec modal pin drop"],
          ],
          [2.1, 2.55, 2.55, 2.65, 2.57], font_size=10.5)

# Bottom Limitations & Challenges
add_card(s5, 0.45, 5.45, 6.08, 1.42, "Key Disadvantages", RED, body_fn=lambda x, y, w, h: add_bullets(s5, x, y, w, h, [
    "High discovery latency due to switching across 3–4 disconnected apps.",
    "No distance-sorted view for spontaneous evening activities near campus.",
], size=11.5, bullet_color=RED, space_after=4))
add_card(s5, 6.79, 5.45, 6.08, 1.42, "Operational Challenges", AMBER, body_fn=lambda x, y, w, h: add_bullets(s5, x, y, w, h, [
    "ISP IP geolocation often misplaces desktop users in distant cities.",
    "Commercial map tiles introduce API-key watermarks and rate limits.",
], size=11.5, bullet_color=AMBER, space_after=4))


# =====================================================================
# SLIDE 6 — PROPOSED SYSTEM
# =====================================================================
s6 = prs.slides.add_slide(BLANK)
add_chrome(s6, 6, "02 • Analysis", "Proposed System — NearNow", "Unified Ephemeral Discovery Architecture & Advantages")

pillars = [
    ("SPATIAL INTELLIGENCE", "Exact Great-Circle Proximity", BLUE, [
        ("Haversine in SQLite:", "Custom Python UDF calculates exact surface distance (km) on every query."),
        ("Dynamic Radius Ring:", "1, 2, 5, and 10 km pills redraw the dashed Leaflet circle instantaneously."),
        ("8 Bengaluru Hubs:", "Instant jump to Indiranagar, Koramangala, Church St, HSR, Jayanagar, Malleshwaram, Whitefield, JP Nagar."),
    ]),
    ("TEMPORAL LIFECYCLE", "Built for Ephemeral Events", TEAL, [
        ("Live Status Engine:", "Classifies events into ongoing, starting_soon, later_today, tomorrow, upcoming, or ended."),
        ("Countdown Badges:", "Shows real-time remaining duration (e.g., Ends in 1h 18m) with pulsing radar dot."),
        ("Smart Priority Sort:", "Ranks live activities first, then orders closest-first within each status tier."),
    ]),
    ("COMMUNITY CROWDSOURCING", "Frictionless Sharing & RSVP", PURPLE, [
        ("Pin-Drop Publishing:", "+ Post Pop-up modal lets anyone publish a temporary activity with timing presets."),
        ("Pydantic Validation:", "Enforces field lengths and typed coordinates before SQLite insertion."),
        ("One-Click RSVP:", "Atomic attendees + 1 counter with browser localStorage duplicate guard."),
    ]),
]
for i, (tag, head, col, bullets) in enumerate(pillars):
    px = 0.45 + i * 4.21
    add_rect(s6, px, 1.28, 4.00, 3.85, WHITE, col, 1.5, radius=True)
    add_rect(s6, px, 1.28, 4.00, 0.72, col)
    add_text(s6, px + 0.18, 1.33, 3.64, 0.24, tag, size=8.5, color=RGBColor(0xE2, 0xE8, 0xF0), bold=True)
    add_text(s6, px + 0.18, 1.57, 3.64, 0.34, head, size=14, color=WHITE, bold=True)
    add_bullets(s6, px + 0.18, 2.15, 3.64, 2.85, bullets, size=11.5, bullet_color=col, space_after=8)

# How it addresses problems
add_card(s6, 0.45, 5.36, 12.42, 1.52, "How NearNow Directly Solves Existing Problems", NAVY_MID, fill=BLUE_TINT, body_fn=lambda x, y, w, h: add_text(
    s6, x, y, w, h,
    "✓ Replaces scattered WhatsApp/Instagram posts with one searchable, radius-filtered map   •   "
    "✓ Eliminates commercial map billing via Leaflet.js + free OpenStreetMap tiles (locally bundled)   •   "
    "✓ Avoids inaccurate ISP IP geolocation by defaulting to Indiranagar with explicit on-demand GPS   •   "
    "✓ Empowers small student/community organizers with 30-second zero-login event publishing and live RSVP feedback.",
    size=12, color=NAVY, bold=False, line_spacing=1.35))


# =====================================================================
# SLIDE 7 — SYSTEM REQUIREMENTS
# =====================================================================
s7 = prs.slides.add_slide(BLANK)
add_chrome(s7, 7, "03 • Specification", "System Requirements", "Functional, Non-Functional, Hardware & Software Specifications")

add_card(s7, 0.45, 1.25, 6.08, 3.25, "Functional Requirements (FR)", BLUE, body_fn=lambda x, y, w, h: add_bullets(s7, x, y, w, h, [
    ("FR1 — Discovery:", "Fetch activities within a chosen radius (1–10 km UI; 0.1–50 km API) sorted by status & distance."),
    ("FR2 — Location Control:", "Support 8 Bengaluru hubs, click-on-map recentering, and on-demand browser GPS."),
    ("FR3 — Multi-Filtering:", "Filter by 7 categories, time window (All / Now / Today), and debounced keyword search."),
    ("FR4 — Event Publishing:", "Create new activities via modal with category, landmark, timing presets & validation."),
    ("FR5 — RSVP Tracking:", "Atomically increment attendee count and prevent duplicate clicks per browser."),
    ("FR6 — Demo Seeding:", "Generate 3–20 sample events around any coordinates via POST /api/events/seed."),
], size=11, space_after=4))

add_card(s7, 6.79, 1.25, 6.08, 3.25, "Non-Functional Requirements (NFR)", TEAL, body_fn=lambda x, y, w, h: add_bullets(s7, x, y, w, h, [
    ("Performance:", "Local API responses under 20 ms avg (measured: 3.39–7.88 ms for /api/* endpoints)."),
    ("Usability:", "Responsive dark glassmorphism UI with bi-directional map ↔ card sync & toast feedback."),
    ("Reliability:", "Local Leaflet vendor bundle with cdnjs fallback; auto port detection (8000→8014)."),
    ("Security (MVP):", "Parameterized SQL queries (SQLi prevention), Pydantic validation, escapeHtml() (XSS)."),
    ("Portability:", "Cross-platform Python + single-file SQLite DB + Dockerfile / render.yaml / netlify.toml."),
    ("Maintainability:", "Modular separation of database, models, seeder, API router, and SPA controller."),
], size=11, bullet_color=TEAL, space_after=4))

add_card(s7, 0.45, 4.72, 6.08, 2.15, "Hardware Requirements (Minimum)", AMBER, body_fn=lambda x, y, w, h: add_table(s7, x, y, w, 1.48,
    ["Component", "Development / Server", "Client Device"],
    [
        ["Processor", "Dual-core 2.0 GHz+", "Any modern CPU / SoC"],
        ["RAM", "4 GB minimum (8 GB rec.)", "2 GB minimum"],
        ["Storage", "200 MB free disk space", "Browser cache (~20 MB)"],
        ["Network / GPS", "Internet for OSM tiles", "Optional GPS receiver"],
    ], [1.65, 2.10, 1.97], header_bg=AMBER, font_size=9.5))

add_card(s7, 6.79, 4.72, 6.08, 2.15, "Software Requirements", INDIGO, body_fn=lambda x, y, w, h: add_table(s7, x, y, w, 1.48,
    ["Layer", "Required Software / Runtime"],
    [
        ["OS", "Windows 10/11, Linux, or macOS"],
        ["Runtime", "Python 3.10+ (tested on Python 3.14.4)"],
        ["Packages", "fastapi>=0.115.0, uvicorn>=0.30.0 (+ pydantic)"],
        ["Browser", "Chrome / Edge / Firefox / Safari (ES6+)"],
    ], [1.45, 4.27], header_bg=INDIGO, font_size=9.5))


# =====================================================================
# SLIDE 8 — TECHNOLOGY STACK (WITH VECTOR LOGO BADGES)
# =====================================================================
s8 = prs.slides.add_slide(BLANK)
add_chrome(s8, 8, "03 • Specification", "Technology Stack", "Actual Languages, Frameworks, Libraries, APIs & Tools Used")

def draw_tech_tile(slide, x, y, w, h, code, name, version, desc, color):
    add_rect(slide, x, y, w, h, WHITE, BORDER, 0.9, radius=True)
    # Vector logo badge
    badge = add_rect(slide, x + 0.14, y + 0.16, 0.72, 0.72, color, radius=True)
    add_text(slide, x + 0.14, y + 0.16, 0.72, 0.72, code, size=14 if len(code) <= 3 else 11,
             color=WHITE, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, font=FONT_MONO)
    add_text(slide, x + 0.96, y + 0.14, w - 1.10, 0.28, name, size=12.5, color=NAVY, bold=True)
    add_text(slide, x + 0.96, y + 0.40, w - 1.10, 0.22, version, size=9.5, color=color, bold=True, font=FONT_MONO)
    add_text(slide, x + 0.96, y + 0.62, w - 1.10, 0.34, desc, size=9.2, color=TEXT_BODY, line_spacing=1.08)

stacks = [
    ("FRONTEND", 1.28, [
        ("HTML", "HTML5", "Semantic SPA", "Structure, modal & filters", RGBColor(0xE3, 0x4F, 0x26)),
        ("JS", "Vanilla JS", "ES6+ IIFE", "State, Fetch API & sync", RGBColor(0xCA, 0x8A, 0x04)),
        ("CSS", "CSS3 + Glass", "styles.css", "Dark theme & pulse anim.", RGBColor(0x25, 0x63, 0xEB)),
        ("TW", "Tailwind CSS", "CDN Script", "Utility layout & spacing", RGBColor(0x02, 0x84, 0xC7)),
    ]),
    ("BACKEND & DATA", 2.95, [
        ("PY", "Python", "3.14.4", "Core runtime & math", RGBColor(0x1E, 0x40, 0xAF)),
        ("FA", "FastAPI", "0.141.1", "Async REST & OpenAPI", RGBColor(0x00, 0x96, 0x88)),
        ("UV", "Uvicorn", "0.53.0", "ASGI web server", RGBColor(0x4F, 0x46, 0xE5)),
        ("SQL", "SQLite 3", "nearnow.db", "Embedded DB + UDF", RGBColor(0xB4, 0x53, 0x09)),
    ]),
    ("APIS, MAPS & TOOLS", 4.62, [
        ("L.js", "Leaflet.js", "1.9.4 Local", "Interactive map engine", RGBColor(0x16, 0xA3, 0x4A)),
        ("OSM", "OpenStreetMap", "Public Tiles", "Free raster PNG map", RGBColor(0x0D, 0x94, 0x88)),
        ("PYD", "Pydantic", "2.13.5", "Request/response schema", RGBColor(0xE1, 0x1D, 0x48)),
        ("OPS", "Docker / Git", "Cloud Ready", "Render • Netlify • GitHub", RGBColor(0x0F, 0x17, 0x2A)),
    ]),
]
for group, gy, items in stacks:
    add_text(s8, 0.45, gy, 3.0, 0.28, group, size=10.5, color=BLUE_DARK, bold=True)
    for i, (code, name, ver, desc, col) in enumerate(items):
        draw_tech_tile(s8, 0.45 + i * 3.15, gy + 0.30, 2.97, 1.06, code, name, ver, desc, col)

# Note banner
add_rect(s8, 0.45, 6.20, 12.42, 0.68, BLUE_TINT, BLUE, 0.9, radius=True)
add_text(s8, 0.65, 6.20, 12.0, 0.68,
         "Additional Browser APIs & Dev Tools:  HTML5 Geolocation API (navigator.geolocation)  •  Web Storage API (localStorage)  •  Google Fonts (Plus Jakarta Sans)  •  Python unittest + httpx TestClient (5 automated tests)  •  Starlette 1.6.0 (via FastAPI)  •  NOTE: Only Tailwind CSS & Google Fonts use CDNs; Leaflet 1.9.4 is bundled locally in static/vendor/.",
         size=10.2, color=NAVY, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.2)


# =====================================================================
# SLIDE 9 — SYSTEM ARCHITECTURE DIAGRAM
# =====================================================================
s9 = prs.slides.add_slide(BLANK)
add_chrome(s9, 9, "04 • Design & UML", "System Architecture Diagram", "3-Tier Client-Server Architecture with Embedded Geospatial Engine")
add_pic_fit(s9, DIAG / "01_system_architecture.png", 0.35, 1.12, 12.63, 5.56)
add_text(s9, 0.45, 6.72, 12.42, 0.32,
         "Request Flow: Browser DOM/Events → app.js Fetch (HTTP REST) → FastAPI + Pydantic → SQLite Haversine UDF → JSON Response → Synchronized Leaflet Pins & Cards.",
         size=10.2, color=TEXT_MUTED, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)


# =====================================================================
# SLIDE 10 — UML USE CASE DIAGRAM
# =====================================================================
s10 = prs.slides.add_slide(BLANK)
add_chrome(s10, 10, "04 • Design & UML", "UML Use Case Diagram", "Actors, System Boundary, «include» and «extend» Relationships")
add_pic_fit(s10, DIAG / "02_use_case_diagram.png", 0.35, 1.12, 12.63, 5.56)
add_text(s10, 0.45, 6.72, 12.42, 0.32,
         "Note: MVP uses open public crowdsourcing — no Authentication, Login, or Admin Actor is implemented in the current version.",
         size=10.2, color=TEXT_MUTED, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)


# =====================================================================
# SLIDE 11 — UML ACTIVITY DIAGRAM
# =====================================================================
s11 = prs.slides.add_slide(BLANK)
add_chrome(s11, 11, "04 • Design & UML", "UML Activity Diagram", "Swimlane Workflow: Discovery, Publishing & RSVP Attendance")
add_pic_fit(s11, DIAG / "03_activity_diagram.png", 0.35, 1.12, 12.63, 5.56)
add_text(s11, 0.45, 6.72, 12.42, 0.32,
         "Captures Start node, 4 swimlanes, decision diamonds (Choose Action, Pydantic Valid, Already Going), 422 retry path, atomic RSVP update, and End node.",
         size=10.2, color=TEXT_MUTED, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)


# =====================================================================
# SLIDE 12 — DFD LEVEL 0 & LEVEL 1
# =====================================================================
s12 = prs.slides.add_slide(BLANK)
add_chrome(s12, 12, "04 • Design & UML", "Data Flow Diagrams (DFD Level 0 & Level 1)", "Context Diagram & Detailed Process Decomposition")

add_rect(s12, 0.35, 1.14, 6.20, 0.30, NAVY_MID)
add_text(s12, 0.35, 1.14, 6.20, 0.30, "LEVEL 0 — CONTEXT DIAGRAM", size=9.5, color=CYAN, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
add_pic_fit(s12, DIAG / "04_dfd_level0.png", 0.35, 1.46, 6.20, 5.05)

add_rect(s12, 6.78, 1.14, 6.20, 0.30, BLUE_DARK)
add_text(s12, 6.78, 1.14, 6.20, 0.30, "LEVEL 1 — DETAILED DATA FLOW DIAGRAM", size=9.5, color=WHITE, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
add_pic_fit(s12, DIAG / "05_dfd_level1.png", 6.78, 1.46, 6.20, 5.05)

add_text(s12, 0.45, 6.64, 12.42, 0.38,
         "Data Stores: D1 = events (SQLite data/nearnow.db)   •   D2 = nearnow_attending (Browser localStorage)   •   Full-resolution PNGs included in presentation/diagrams/.",
         size=10, color=TEXT_MUTED, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)


# =====================================================================
# SLIDE 13 — UML SEQUENCE DIAGRAM
# =====================================================================
s13 = prs.slides.add_slide(BLANK)
add_chrome(s13, 13, "04 • Design & UML", "UML Sequence Diagram", "Interactions Across User, SPA, Leaflet, FastAPI, SQLite & OSM")
add_pic_fit(s13, DIAG / "06_sequence_diagram.png", 0.35, 1.12, 12.63, 5.56)
add_text(s13, 0.45, 6.72, 12.42, 0.32,
         "Illustrates synchronous REST requests, dashed JSON responses, activation bars, and the [alt] validation fragment inside POST /api/events.",
         size=10.2, color=TEXT_MUTED, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)


# =====================================================================
# SLIDE 14 — DATABASE DESIGN & ER DIAGRAM
# =====================================================================
s14 = prs.slides.add_slide(BLANK)
add_chrome(s14, 14, "04 • Design & UML", "Database Design & ER Diagram", "Implemented SQLite Physical Schema vs. Proposed Normalized v2")
add_pic_fit(s14, DIAG / "07_er_diagram.png", 0.35, 1.12, 12.63, 5.56)
add_text(s14, 0.45, 6.72, 12.42, 0.32,
         "MVP uses a single denormalized table (events, 14 cols, 3 indexes, 0 FKs) for zero-join speed. Right panel clearly denotes proposed v2 normalization.",
         size=10.2, color=TEXT_MUTED, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)


# =====================================================================
# SLIDE 15 — MODULE DESCRIPTION
# =====================================================================
s15 = prs.slides.add_slide(BLANK)
add_chrome(s15, 15, "05 • Modules", "Module Description", "Cohesive Breakdown of All Implemented Source Modules")

add_table(s15, 0.45, 1.25, 12.42, 4.78,
          ["Module (File)", "Purpose", "Main Operations", "Input → Output", "Interacts With"],
          [
              ["Database Module\nbackend/database.py", "SQLite lifecycle & spatial math", "init_db(), get_db(), haversine_distance() UDF registration", "lat/lon coords → km distance; DB path → connection", "app.py, seeder.py,\ndata/nearnow.db"],
              ["Models Module\nbackend/models.py", "Type-safe API validation", "EventBase, EventCreate, EventResponse, SeedRequest, RSVPResponse", "Raw JSON → validated Pydantic objects or 422 error", "app.py (FastAPI\nrequest parsing)"],
              ["Seeder Module\nbackend/seeder.py", "Bengaluru sample data generator", "generate_random_coords(), seed_events_around(), seed_all_bangalore_areas()", "center lat/lng + count → 6–48 SQLite rows", "database.py,\napp.py startup"],
              ["REST API Controller\nbackend/app.py", "HTTP routing & lifecycle engine", "GET/POST /api/events, /attend, /seed, /categories, compute_event_status()", "Query / JSON payload → sorted JSON + status badges", "database, models,\nseeder, static/"],
              ["Frontend SPA\nstatic/index.html, styles.css, app.js", "UI, state & bi-directional map", "initMap(), updateLocation(), fetchEvents(), handleAttend(), escapeHtml()", "User clicks / GPS → Leaflet pins, cards & toasts", "REST API, Leaflet,\nOSM, localStorage"],
              ["Launcher & Ops\nrun.py, Dockerfile, netlify.toml", "Startup & cloud deployment", "UTF-8 console fix, port scan (8000→8014), container & proxy configs", "python run.py → live Uvicorn server + browser", "uvicorn, app.py,\nRender / Netlify"],
          ],
          [2.18, 2.02, 3.12, 2.95, 2.15], font_size=9.8)

# Bottom folder structure bar
add_rect(s15, 0.45, 6.20, 12.42, 0.72, NAVY_MID, radius=True)
add_text(s15, 0.65, 6.22, 12.0, 0.68,
         "Project Directory:  nearnow/  ├─ backend/ (__init__.py, app.py, database.py, models.py, seeder.py)   ├─ static/ (index.html, app.js, styles.css, vendor/leaflet.*)   ├─ data/nearnow.db   ├─ tests/test_backend.py   └─ run.py, Dockerfile, render.yaml, netlify.toml, Procfile",
         size=9.6, color=CYAN, font=FONT_MONO, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.22)


# =====================================================================
# SLIDE 16 — APPLICATION WORKFLOW FLOWCHART
# =====================================================================
s16 = prs.slides.add_slide(BLANK)
add_chrome(s16, 16, "05 • Modules", "Application Workflow Flowchart", "Step-by-Step Execution from Startup to Interactive Discovery")
add_pic_fit(s16, DIAG / "08_application_workflow.png", 0.35, 1.12, 12.63, 5.56)
add_text(s16, 0.45, 6.72, 12.42, 0.32,
         "Three clear execution phases: (1) Bootstrap & Seed, (2) Spatial Fetch & Render, (3) Reactive User Mutation Loop.",
         size=10.2, color=TEXT_MUTED, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)


# =====================================================================
# SLIDE 17 — SCREENSHOT 1: MAIN DASHBOARD
# =====================================================================
s17 = prs.slides.add_slide(BLANK)
add_chrome(s17, 17, "06 • Demo", "Application Screenshot — Live Discovery Dashboard", "Genuine Capture from http://127.0.0.1:8001 (Indiranagar Default)")

add_pic_fit(s17, SHOT / "01_dashboard.png", 0.40, 1.18, 9.15, 5.65)

add_card(s17, 9.75, 1.18, 3.15, 5.65, "Key UI Highlights", BLUE, body_fn=lambda x, y, w, h: add_bullets(s17, x, y, w, h, [
    ("Top Nav Bar:", "NearNow Bengaluru Live badge, 8-hub dark dropdown, 1–10 km radius pills, GPS & + Post Pop-up button."),
    ("Filter Carousel:", "7 category chips, time selector (Any / Happening Now / Today), and debounced keyword search."),
    ("Live Feed (Left):", "6 active events in 2 km radius sorted by status & proximity (e.g., 1.14 km • Ends in 1h 18m)."),
    ("Category Glow:", "Left neon accent stripe distinguishes Music, College, Art, Food & Market cards."),
    ("OSM Map (Right):", "Watermark-free OpenStreetMap tiles, pulsing Discovery Center dot & dashed 2 km ring."),
], size=10.5, space_after=9))


# =====================================================================
# SLIDE 18 — SCREENSHOTS 2 & 3: MAP POPUP & CREATE MODAL
# =====================================================================
s18 = prs.slides.add_slide(BLANK)
add_chrome(s18, 18, "06 • Demo", "Application Screenshots — Map Popup & Create Modal", "Bi-Directional Sync & Crowdsourced Pop-up Publishing")

# Left screenshot: Map popup
add_rect(s18, 0.45, 1.18, 6.08, 0.34, NAVY_MID)
add_text(s18, 0.45, 1.18, 6.08, 0.34, "INTERACTIVE MAP PIN POPUP (CARD CLICK SYNC)", size=9.5, color=CYAN, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
add_pic_fit(s18, SHOT / "02_map_popup.png", 0.45, 1.54, 6.08, 3.92)
add_rect(s18, 0.45, 5.56, 6.08, 1.05, WHITE, BORDER, 0.8, radius=True)
add_text(s18, 0.62, 5.66, 5.74, 0.85,
         "Clicking the Rooftop Sunset Jazz & Saxophone card triggers map.flyTo() and opens a dark glassmorphism popup displaying live countdown (ENDS IN 1H 19M), distance (1.14 km away), landmark, 🔥 26 going, and the +1 I'm Going RSVP button.",
         size=10.5, color=TEXT_BODY, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.22)

# Right screenshot: Post Pop-up Modal
add_rect(s18, 6.80, 1.18, 6.08, 0.34, BLUE_DARK)
add_text(s18, 6.80, 1.18, 6.08, 0.34, "POST A POP-UP / TEMPORARY ACTIVITY MODAL", size=9.5, color=WHITE, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
add_pic_fit(s18, SHOT / "03_post_modal.png", 6.80, 1.54, 6.08, 3.92)
add_rect(s18, 6.80, 5.56, 6.08, 1.05, WHITE, BORDER, 0.8, radius=True)
add_text(s18, 6.97, 5.66, 5.74, 0.85,
         "High z-index (z-[9999]) modal lets organizers choose from 8 categories, enter title/landmark/details, pick start & duration presets, lock Discovery Pin coordinates (12.9784, 77.6408), and publish instantly via POST /api/events.",
         size=10.5, color=TEXT_BODY, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.22)

# Honest note about no login/admin
add_text(s18, 0.45, 6.72, 12.42, 0.32,
         "Scope Note: NearNow MVP has no Login, Registration, or Admin Panel — all views shown above are genuine captures from the live running application.",
         size=9.8, color=AMBER, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)


# =====================================================================
# SLIDE 19 — SCREENSHOT 4: SWAGGER API DOCS
# =====================================================================
s19 = prs.slides.add_slide(BLANK)
add_chrome(s19, 19, "06 • Demo", "Application Screenshot — OpenAPI / Swagger UI (/docs)", "Auto-Generated Interactive REST API Documentation & Endpoint Summary")

add_pic_fit(s19, SHOT / "04_swagger_docs.png", 0.42, 1.18, 7.05, 5.60)

add_card(s19, 7.66, 1.18, 5.22, 5.60, "Implemented REST Endpoints (app.py)", TEAL, body_fn=lambda x, y, w, h: add_table(s19, x, y, w, 3.70,
    ["Method & Route", "Function & Description"],
    [
        ["GET /api/events", "Haversine radius filter, category, time, LIKE search & sort"],
        ["POST /api/events", "Pydantic validation, UUID id & SQLite INSERT"],
        ["POST /api/events/{id}/attend", "Atomic attendees + 1 (404 if missing)"],
        ["POST /api/events/seed", "Seed 3–20 Bengaluru demo rows around coords"],
        ["GET /api/categories", "Returns 8 activity category specs + emojis"],
        ["GET / , /styles.css , /app.js", "SPA root (no-cache) & fallback asset routes"],
    ], [2.10, 2.76], header_bg=TEAL, font_size=9.3))

add_rect(s19, 7.84, 5.58, 4.86, 1.00, TEAL_TINT, TEAL, 0.9, radius=True)
add_text(s19, 8.00, 5.66, 4.54, 0.84,
         "OpenAPI 3.1 • FastAPI 0.141.1\n6 Pydantic Schemas auto-documented\nInteractive \"Try it out\" live testing enabled directly in browser at http://127.0.0.1:8001/docs",
         size=10, color=NAVY, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.28)


# =====================================================================
# SLIDE 20 — IMPLEMENTATION DETAILS
# =====================================================================
s20 = prs.slides.add_slide(BLANK)
add_chrome(s20, 20, "07 • Engineering", "Implementation Details", "Algorithms, Lifecycle Engine, API Integration & Security Choices")

# Haversine Formula Card
add_card(s20, 0.45, 1.25, 6.08, 2.72, "1. Haversine Great-Circle Algorithm (database.py)", BLUE, body_fn=lambda x, y, w, h: None)
add_rect(s20, 0.65, 1.80, 5.68, 0.72, NAVY_MID, radius=True)
add_text(s20, 0.65, 1.82, 5.68, 0.68,
         "a = sin²(Δφ/2) + cos(φ₁)·cos(φ₂)·sin²(Δλ/2)\nd = 2 · R · atan2(√a, √(1−a))     [R = 6,371 km]",
         size=12, color=CYAN, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, font=FONT_MONO, line_spacing=1.25)
add_bullets(s20, 0.65, 2.62, 5.68, 1.24, [
    ("SQLite UDF:", "Registered via conn.create_function('haversine', 4, haversine_distance)."),
    ("Query Usage:", "Filters directly inside SQL WHERE haversine(...) <= ? rounded to 2 decimals."),
    ("Complexity:", "O(1) per row calculation; linear scan O(N) — fast for city-scale MVPs."),
], size=10.5, space_after=4)

# Lifecycle Engine Card
add_card(s20, 6.79, 1.25, 6.08, 2.72, "2. Temporal Lifecycle Engine (app.py)", TEAL, body_fn=lambda x, y, w, h: add_table(s20, x, y, w, 2.04,
    ["Status", "Condition vs. now()", "UI Badge / Priority"],
    [
        ["ongoing", "starts_at ≤ now ≤ ends_at", "🟢 Ends in Xh Ym  (P0)"],
        ["starting_soon", "0 < Δstart ≤ 120 mins", "🟡 Starts in Xm  (P1)"],
        ["later_today", "Same calendar date", "⚪ Today at HH:MM  (P2)"],
        ["tomorrow", "date == today + 1 day", "📅 Tomorrow  (P3)"],
        ["ended", "now > ends_at", "⌛ Ended  (P5)"],
    ], [1.35, 2.15, 2.22], header_bg=TEAL, font_size=9.2))

# Security & Validation Card
add_card(s20, 0.45, 4.18, 6.08, 2.68, "3. Validation & Security Mechanisms", INDIGO, body_fn=lambda x, y, w, h: add_bullets(s20, x, y, w, h, [
    ("SQL Injection Guard:", "Every SQL query uses parameterized '?' placeholders (zero string concatenation)."),
    ("XSS Prevention:", "escapeHtml() sanitizes title, location, description & creator before DOM render."),
    ("Pydantic Schemas:", "EventCreate enforces title (2–120), desc (≤500), spot (2–150) & float coords."),
    ("Query Bounds:", "radius_km constrained to [0.1, 50.0]; seed count clamped to [3, 20]."),
    ("Known Gap:", "CORS allow_origins=['*'] and no auth — flagged for production hardening."),
], size=10.8, bullet_color=INDIGO, space_after=5))

# Frontend & Ops Card
add_card(s20, 6.79, 4.18, 6.08, 2.68, "4. Frontend Resilience & Ops Tricks", PURPLE, body_fn=lambda x, y, w, h: add_bullets(s20, x, y, w, h, [
    ("Local Leaflet Bundle:", "leaflet.js & CSS stored in static/vendor/ to eliminate unpkg CDN timeouts."),
    ("Debounce & Smooth UX:", "200 ms search debounce + map.flyTo() glides + 200 ms area switches."),
    ("Windows Safe Launcher:", "run.py forces UTF-8 stdout and auto-scans ports 8000–8014."),
    ("Zero-CORS Proxy:", "netlify.toml proxies /api/* → Render backend when split-deployed."),
    ("Polar Sampling:", "seeder.py uses r = R·√U(0.04, 1) for uniform circular distribution."),
], size=10.8, bullet_color=PURPLE, space_after=5))


# =====================================================================
# SLIDE 21 — TESTING
# =====================================================================
s21 = prs.slides.add_slide(BLANK)
add_chrome(s21, 21, "08 • Verification", "Software Testing", "Executed Automated Tests (tests/test_backend.py) vs. Proposed Test Plan")

add_rect(s21, 0.45, 1.24, 12.42, 0.40, TEAL_TINT, TEAL, 0.9, radius=True)
add_text(s21, 0.65, 1.24, 12.0, 0.40,
         "EXECUTED COMMAND:   python -m unittest tests.test_backend -v     |     RESULT:   Ran 5 tests in 0.240 s   —   OK (100% Passed, 24 Dec 2026)",
         size=10.5, color=TEAL, bold=True, valign=MSO_ANCHOR.MIDDLE, font=FONT_MONO)

# Executed Tests Table
add_text(s21, 0.45, 1.72, 12.0, 0.26, "ACTUAL EXECUTED UNIT & INTEGRATION TEST CASES (unittest + FastAPI TestClient)", size=10, color=BLUE_DARK, bold=True)
add_table(s21, 0.45, 2.00, 12.42, 2.72,
          ["TC ID", "Type", "Test Case / Method", "Input", "Expected Output", "Actual Output", "Status"],
          [
              ["TC-01", "Unit", "test_haversine_distance", "CP (28.6304, 77.2177) → India Gate (28.6129, 77.2295)", "1.8 km < d < 2.7 km", "d in range (~2.26 km)", "PASS ✓"],
              ["TC-02", "Integration", "test_seeder_and_query", "Seed 6 events; GET /api/events?radius_km=10", "6 seeded; HTTP 200; ≥1 event", "6 seeded; HTTP 200; returned", "PASS ✓"],
              ["TC-03", "System / CRUD", "test_create_and_attend_event", "POST /api/events → POST /events/{id}/attend", "HTTP 200; attendees 1 → 2", "HTTP 200; attendees = 2", "PASS ✓"],
              ["TC-04", "Functional", "test_categories_endpoint", "GET /api/categories", "HTTP 200; live_music, sports, market, food", "HTTP 200; all 8 present", "PASS ✓"],
              ["TC-05", "System / UI", "test_static_serving", "GET /", "HTTP 200; contains 'NearNow'", "HTTP 200; HTML served", "PASS ✓"],
          ],
          [0.72, 1.15, 2.65, 2.62, 2.28, 2.02, 0.98], header_bg=NAVY_MID, font_size=8.6, status_col=6)

# Clearly Separated Proposed Tests
add_text(s21, 0.45, 4.86, 12.0, 0.26, "PROPOSED / NOT YET EXECUTED TESTS (RECOMMENDED FOR PRODUCTION RELEASE)", size=10, color=AMBER, bold=True)
add_table(s21, 0.45, 5.14, 12.42, 1.72,
          ["TC ID", "Category", "Proposed Test Scenario", "Target Verification", "Status"],
          [
              ["PT-01", "Negative / Validation", "POST /api/events with 1-char title or invalid lat/lng", "Confirm HTTP 422 Pydantic rejection", "PROPOSED"],
              ["PT-02", "E2E / Browser UI", "Playwright/Selenium test across hub switch, search & modal", "Verify DOM + map pin sync across viewports", "PROPOSED"],
              ["PT-03", "Load / Stress", "Locust / k6 with 100 concurrent users & 10,000 rows", "Identify SQLite write-lock & scan limits", "PROPOSED"],
              ["PT-04", "Security", "OWASP ZAP scan + XSS payload fuzzing + CORS audit", "Verify zero injection & strict origin policy", "PROPOSED"],
          ],
          [0.75, 1.85, 4.65, 3.85, 1.32], header_bg=AMBER, font_size=9.3, status_col=4)


# =====================================================================
# SLIDE 22 — RESULTS AND DISCUSSION
# =====================================================================
s22 = prs.slides.add_slide(BLANK)
add_chrome(s22, 22, "08 • Verification", "Results & Discussion", "Actual Measured Performance, Live Outcomes & Objective Alignment")

# Left: Real measured benchmark chart
add_pic_fit(s22, DIAG / "09_api_benchmark.png", 0.42, 1.24, 7.25, 3.85)

# Left bottom: Live DB distribution
add_rect(s22, 0.45, 5.25, 7.20, 1.56, WHITE, BORDER, 0.9, radius=True)
add_text(s22, 0.65, 5.36, 6.80, 0.28, "LIVE SQLITE DATABASE DISTRIBUTION (49 ACTIVE BENGALURU EVENTS)", size=9.8, color=BLUE_DARK, bold=True)
cats = [("Exhibit", 8, PURPLE), ("Food", 8, RED), ("Music", 8, RGBColor(0xEC, 0x48, 0x99)),
        ("Market", 8, AMBER), ("College", 6, BLUE), ("Sports", 6, TEAL), ("Social", 5, EMERALD)]
for i, (cn, cnt, cc) in enumerate(cats):
    bx = 0.65 + i * 0.98
    bh = (cnt / 8.0) * 0.48
    add_rect(s22, bx, 6.38 - bh, 0.66, bh, cc, radius=False)
    add_text(s22, bx, 6.16 - bh, 0.66, 0.20, str(cnt), size=9.5, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
    add_text(s22, bx - 0.10, 6.42, 0.86, 0.24, cn, size=8.5, color=TEXT_BODY, bold=True, align=PP_ALIGN.CENTER)

# Right: Outcomes vs Objectives
add_card(s22, 7.90, 1.24, 4.97, 5.57, "Objectives Achievement & Key Findings", BLUE, body_fn=lambda x, y, w, h: add_bullets(s22, x, y, w, h, [
    ("✓ Spatial Discovery:", "Exact Haversine filtering working across 1–10 km (avg 5.48 ms at 2 km, 7.88 ms at 10 km)."),
    ("✓ Zero-Key Mapping:", "20/20 OpenStreetMap tiles loaded visibly in live Indiranagar browser test."),
    ("✓ Live Lifecycles:", "Status badges (Ends in 1h 18m) accurately prioritize active pop-ups above ended ones."),
    ("✓ End-to-End CRUD:", "Creating a pop-up and clicking +1 I'm Going persist cleanly across reloads."),
    ("✓ Live API Docs:", "8 FastAPI endpoints & 6 Pydantic schemas verified at /docs (avg 1.84 ms)."),
    ("Observation 1:", "GET / (22.5 KB) averaged 19.34 ms (min 3.69 ms) due to first-hit disk read."),
    ("Observation 2:", "External OSM tile load time depends on user WAN speed, not FastAPI."),
    ("Doc Note:", "README.md still cites CartoDB in one line; live app.js uses OSM tiles."),
], size=10.6, bullet_color=TEAL, space_after=7))


# =====================================================================
# SLIDE 23 — ADVANTAGES & LIMITATIONS
# =====================================================================
s23 = prs.slides.add_slide(BLANK)
add_chrome(s23, 23, "09 • Evaluation", "Advantages & Limitations", "Balanced Technical Assessment of the Current MVP")

add_card(s23, 0.45, 1.28, 6.08, 4.58, "Major Advantages", TEAL, body_fn=lambda x, y, w, h: add_bullets(s23, x, y, w, h, [
    ("Ephemeral Activity Focus:", "Purpose-built for temporary pop-ups rather than permanent commercial venues."),
    ("Zero External Map Billing:", "OpenStreetMap + locally bundled Leaflet 1.9.4 eliminate API keys and watermarks."),
    ("Sub-10 ms Local Queries:", "Embedded SQLite Haversine UDF avoids separate GIS server overhead."),
    ("Instant UX & Sync:", "Bi-directional map ↔ card linking, smooth flyTo(), 200 ms debounced search."),
    ("Accurate Bengaluru Default:", "Avoids ISP IP mis-routing to distant cities; GPS remains on-demand."),
    ("Auto-Documented API:", "FastAPI exposes interactive OpenAPI 3.1 Swagger docs out of the box."),
    ("Cloud-Ready Packaging:", "Includes Dockerfile, render.yaml, Procfile, and netlify.toml proxy rules."),
], size=11.5, bullet_color=TEAL, space_after=8))

add_card(s23, 6.79, 1.28, 6.08, 4.58, "Current Limitations & Constraints", RED, body_fn=lambda x, y, w, h: add_bullets(s23, x, y, w, h, [
    ("No Authentication / RBAC:", "No user accounts, login, organizer edit/delete controls, or admin moderation."),
    ("Permissive CORS Policy:", "allow_origins=['*'] is configured for dev convenience — must lock down in prod."),
    ("Client-Side RSVP Guard:", "localStorage prevents casual double clicks, not multi-browser/API spam."),
    ("SQLite Scan & Write Locks:", "Haversine runs a full table scan O(N); SQLite limits heavy concurrent writes."),
    ("No Auto-Expiry Job:", "Ended events stay in nearnow.db unless manually cleaned or filtered out."),
    ("Manual Pin Coordinates:", "Create modal locks Discovery Center pin; drag-pin picker inside modal is not built."),
    ("No Live Push Updates:", "Changes by other users require filter change, reload, or manual refresh."),
], size=11.5, bullet_color=RED, space_after=8))

# Bottom constraint note
add_rect(s23, 0.45, 6.08, 12.42, 0.78, AMBER_TINT, AMBER, 1.0, radius=True)
add_text(s23, 0.65, 6.08, 12.0, 0.78,
         "Technical Constraint Note:  Browser Geolocation API (navigator.geolocation) requires HTTPS in production (or localhost during development). Split deployment via Netlify (HTTPS) + Render/Railway (HTTPS) satisfies this security requirement cleanly.",
         size=11, color=NAVY, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.2)


# =====================================================================
# SLIDE 24 — FUTURE ENHANCEMENTS
# =====================================================================
s24 = prs.slides.add_slide(BLANK)
add_chrome(s24, 24, "09 • Evaluation", "Future Enhancements", "Roadmap for Production Scale, Security & Real-Time Engagement")

roadmap = [
    ("PHASE 1 — SECURITY & AUTH", "Hardening & Moderation", BLUE, [
        "JWT / OAuth2 login (Google / Email OTP).",
        "Normalized USERS & RSVPS tables (Slide 14 v2).",
        "Organizer edit/cancel own pop-ups.",
        "Admin moderation queue & report-abuse flag.",
        "Restrict CORS origins + rate limiting.",
    ]),
    ("PHASE 2 — SCALABILITY", "City-Scale Infrastructure", TEAL, [
        "Migrate SQLite → PostgreSQL + PostGIS.",
        "Add GiST spatial index (ST_DWithin) for O(log N).",
        "Redis caching for hot neighborhood queries.",
        "Automated cron job to archive expired events.",
        "Full CI/CD pipeline with pytest & Playwright.",
    ]),
    ("PHASE 3 — FEATURES & UX", "Rich Discovery Experience", INDIGO, [
        "WebSocket live feed & real-time RSVP counters.",
        "Draggable pin selector inside Post modal.",
        "Event photos, comments, QR check-in & share links.",
        "Marker clustering for dense city-center view.",
        "Multi-city support beyond Bengaluru hubs.",
    ]),
    ("PHASE 4 — INTEGRATIONS", "Ecosystem & Mobile", PURPLE, [
        "Progressive Web App (PWA) & offline shell.",
        "Push alerts for nearby events starting soon.",
        "Google / Apple Calendar (.ics) export.",
        "Map directions deep-link (OSM / Google Maps).",
        "AI/NLP category auto-tagging & spam detection.",
    ]),
]
for i, (tag, head, col, items) in enumerate(roadmap):
    rx = 0.45 + i * 3.16
    add_rect(s24, rx, 1.30, 2.95, 4.90, WHITE, col, 1.3, radius=True)
    add_rect(s24, rx, 1.30, 2.95, 0.78, col)
    add_text(s24, rx + 0.14, 1.37, 2.67, 0.22, tag, size=8, color=RGBColor(0xE2, 0xE8, 0xF0), bold=True)
    add_text(s24, rx + 0.14, 1.60, 2.67, 0.36, head, size=13, color=WHITE, bold=True)
    add_bullets(s24, rx + 0.16, 2.24, 2.63, 3.80, items, size=11, bullet_color=col, space_after=10)

add_rect(s24, 0.45, 6.38, 12.42, 0.50, NAVY_MID, radius=True)
add_text(s24, 0.65, 6.38, 12.0, 0.50,
         "Timeline Estimate:   Phase 1 (Weeks 1–3)   →   Phase 2 (Weeks 4–6)   →   Phase 3 (Weeks 7–10)   →   Phase 4 (Weeks 11–14)",
         size=10.5, color=CYAN, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)


# =====================================================================
# SLIDE 25 — CONCLUSION & THANK YOU
# =====================================================================
s25 = prs.slides.add_slide(BLANK)
set_bg(s25, NAVY)
add_rect(s25, 0, 0, 0.18, 7.5, CYAN)
add_rect(s25, 0, 7.12, 13.333, 0.38, RGBColor(0x07, 0x0B, 0x14))
add_text(s25, 0.45, 7.12, 9.0, 0.38, "NearNow — What's Happening Around Me?  |  Final Project Presentation", size=9, color=RGBColor(0x94, 0xA3, 0xB8), valign=MSO_ANCHOR.MIDDLE)
add_rect(s25, 12.42, 7.18, 0.58, 0.26, BLUE, radius=True)
add_text(s25, 12.42, 7.18, 0.58, 0.26, f"25/{TOTAL_SLIDES}", size=8.5, color=WHITE, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

add_rect(s25, 0.72, 0.90, 2.55, 0.34, RGBColor(0x1E, 0x3A, 0x8A), CYAN, 1.0, radius=True)
add_text(s25, 0.72, 0.90, 2.55, 0.34, "CONCLUSION & SUMMARY", size=9.5, color=CYAN, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

add_text(s25, 0.72, 1.48, 7.4, 0.65, "Key Project Achievements", size=28, color=WHITE, bold=True)
add_rect(s25, 0.72, 2.16, 1.6, 0.06, CYAN)
add_bullets(s25, 0.72, 2.42, 7.2, 3.30, [
    ("Real-World Gap Solved:", "Built a focused platform for spontaneous, temporary local activities instead of static business listings."),
    ("Geospatial + Temporal Core:", "Combined SQLite Haversine distance queries with live countdown badges and priority sorting."),
    ("Zero-Cost Open Mapping:", "Delivered watermark-free OpenStreetMap + locally bundled Leaflet 1.9.4 with zero API billing."),
    ("Verified Quality:", "5/5 automated unit & integration tests passing (0.240 s) and sub-10 ms local spatial API latency."),
    ("Honest Engineering:", "Documented MVP constraints transparently alongside a clear PostGIS + JWT v2 architecture roadmap."),
], size=12.8, color=RGBColor(0xE2, 0xE8, 0xF0), bullet_color=CYAN, prefix_color=CYAN, space_after=12)

# GitHub & Live Info Card
add_rect(s25, 0.72, 5.75, 7.1, 0.98, NAVY_LIGHT, RGBColor(0x33, 0x41, 0x55), 1.0, radius=True)
add_text(s25, 0.96, 5.88, 6.6, 0.34, "SOURCE CODE & DOCUMENTATION", size=9.5, color=CYAN, bold=True)
add_text(s25, 0.96, 6.18, 6.6, 0.38, "GitHub:  https://github.com/Rahulcrathod/nearnow    |    Swagger: /docs", size=12, color=WHITE, font=FONT_MONO)

# Right panel: Thank You & Q&A
add_rect(s25, 8.35, 1.15, 4.35, 5.58, BLUE_DARK, CYAN, 1.5, radius=True)
add_text(s25, 8.55, 2.00, 3.95, 0.85, "Thank You!", size=38, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
add_rect(s25, 9.72, 2.95, 1.2, 0.06, CYAN)
add_text(s25, 8.65, 3.25, 3.75, 0.78, "Questions & Answers", size=22, color=CYAN, bold=True, align=PP_ALIGN.CENTER)
add_text(s25, 8.65, 4.05, 3.75, 1.10,
         "I welcome your feedback, suggestions, and questions regarding the architecture, implementation, or future roadmap of NearNow.",
         size=12.5, color=RGBColor(0xE2, 0xE8, 0xF0), align=PP_ALIGN.CENTER, line_spacing=1.3)
add_text(s25, 8.65, 5.45, 3.75, 0.80,
         "[Student Name]  •  [USN]\n[Guide Name]  •  [College Name]",
         size=11.5, color=WHITE, bold=True, align=PP_ALIGN.CENTER, line_spacing=1.45)
add_transition(s25)

# Save PPTX
prs.save(str(PPTX_OUT))
print(f"Saved editable PPTX: {PPTX_OUT}  ({PPTX_OUT.stat().st_size:,} bytes, {len(prs.slides)} slides)")
