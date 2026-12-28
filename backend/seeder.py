import random
import uuid
import math
from datetime import datetime, timedelta
from .database import get_db

CATEGORIES = [
    {
        "category": "live_music",
        "emoji": "🎸",
        "templates": [
            ("Acoustic Busking & Indie Jam", "Local indie musicians jamming classic rock and acoustic tunes. Bring your vibe and chill.", "Church Street Pedestrian Walkway (Near Blossom)"),
            ("Rooftop Sunset Jazz & Saxophone", "Smooth sundowner jazz performance with chilled cold brews and evening vibes.", "Indiranagar 12th Main Courtyard"),
            ("Open-Air Acoustic Gig in the Park", "Unplugged acoustic singer-songwriters performing under the evening trees.", "Cubbon Park Bandstand Steps"),
        ]
    },
    {
        "category": "sports",
        "emoji": "⚽",
        "templates": [
            ("Casual 7v7 Turf Football Pickup", "Friendly fast-paced football game, 2 spots open for wingers/midfielders! All levels welcome.", "Koramangala 5th Block Turf Ground"),
            ("Evening Basketball 3v3 Shootout", "Half-court hoops under the floodlights. Winner stays on!", "HSR Layout Sector 1 BDA Ground"),
            ("Casual Badminton Doubles Rally", "Rackets and shuttles ready, looking for 2 more players to rotate and play sets.", "Indiranagar Club Badminton Arena"),
        ]
    },
    {
        "category": "market",
        "emoji": "🛍️",
        "templates": [
            ("Weekend Flea & Thrift Pop-up", "Vintage oversized tees, thrifted cargo, vinyl records, stickers, and handmade charms.", "Indiranagar 100ft Road Walkway"),
            ("Artisan Handmade Pottery & Craft Bazaar", "Local potters, botanical candle makers, and quirky handmade stationery makers.", "Jayanagar 4th Block Complex Promenade"),
            ("Organic Sourdough & Farmers Market", "Fresh organic greens, artisanal sourdough bread, kombucha, and wild honey tasting.", "Malleshwaram 8th Cross Artisan Lane"),
        ]
    },
    {
        "category": "exhibition",
        "emoji": "🎨",
        "templates": [
            ("Open-Air Canvas & Street Spray Art", "Live mural painting by 4 city street artists. Watch massive canvases come alive.", "Church Street Metro Underpass Art Space"),
            ("Student Photography & Print Showcase", "Striking documentary prints and risographs capturing Bengaluru's street life.", "Karnataka Chitrakala Parishath (CKP) Lawn"),
            ("Independent Theatre & Art Installation", "Miniature interactive stage installations, live monologues, and visual art.", "Ranga Shankara Foyer, JP Nagar"),
        ]
    },
    {
        "category": "college",
        "emoji": "🎓",
        "templates": [
            ("Campus Robotics & Drone Racing Demo", "Engineering students demoing autonomous obstacle mini-drones. Spectators welcome.", "PES / RV Campus Tech Deck"),
            ("Inter-College Acoustic Band Battle", "Top college music bands competing for best original set. Free student entry.", "Christ University Central Campus Amphitheater"),
            ("Indie Short Film Screenings & Director Q&A", "5 student-directed short films followed by open-air terrace discussion.", "BMS College Humanities Deck"),
        ]
    },
    {
        "category": "food",
        "emoji": "🍜",
        "templates": [
            ("Street Food Crawl & Bao Truck Pop-up", "Crispy dosas, steamed bao buns, hot piping ramen bowls, and artisanal dessert waffles.", "VV Puram / Food Street Hub"),
            ("Taco Pop-up & Fiery Hot Sauce Challenge", "Handmade corn tortillas, authentic slow-braised fillings, and fiery homemade salsas.", "Koramangala 4th Block Food Strip"),
            ("Dessert Alley & Boba Festival", "Brown sugar boba, churro bites, matcha soft-serve, and warm cookies.", "Indiranagar Dessert Alley"),
        ]
    },
    {
        "category": "community",
        "emoji": "🤝",
        "templates": [
            ("Sunset Yoga & Breathwork under the Trees", "Bring your mat or towel for a relaxing 50-minute sunset flow. Open and free to all.", "Cubbon Park Bamboo Grove"),
            ("Board Game & Catan Social Meetup", "Catan, Ticket to Ride, Codenames, and Dixit. Beginners taught in 5 minutes!", "HSR Layout Sector 2 Community Center"),
            ("Neighborhood Plant & Seedling Swap", "Bring rooted cuttings, monstera babies, or surplus ceramic pots to swap with fellow plant lovers.", "Lalbagh Botanical Garden Gazebo"),
        ]
    }
]

def generate_random_coords(center_lat: float, center_lon: float, max_radius_km: float = 3.0):
    """Generate random coordinates uniformly distributed within a circle of radius max_radius_km."""
    # 1 degree of latitude is approx 111 km
    r = max_radius_km * math.sqrt(random.uniform(0.04, 1.0))
    theta = random.uniform(0, 2 * math.pi)
    
    delta_lat = (r * math.cos(theta)) / 111.0
    delta_lon = (r * math.sin(theta)) / (111.0 * math.cos(math.radians(center_lat)))
    
    return round(center_lat + delta_lat, 6), round(center_lon + delta_lon, 6)

def seed_events_around(center_lat: float, center_lon: float, count: int = 10):
    conn = get_db()
    cursor = conn.cursor()
    
    now = datetime.now()
    created_events = []
    
    # Pick a balanced mix from categories
    selected_cats = random.sample(CATEGORIES, min(count, len(CATEGORIES)))
    if count > len(CATEGORIES):
        selected_cats += random.choices(CATEGORIES, k=count - len(CATEGORIES))
    
    time_scenarios = [
        # Ongoing now (started 30m ago, ends in 1h 30m)
        (-30, 120),
        # Ongoing now (started 45m ago, ends in 2h 15m)
        (-45, 180),
        # Ongoing now (started 15m ago, ends in 2h 45m)
        (-15, 180),
        # Starting soon (in 20 mins, ends in 2h 20m)
        (20, 140),
        # Starting soon (in 45 mins, ends in 3h)
        (45, 180),
        # Today evening (in 2 hours, ends in 5h)
        (120, 300),
        # Tonight (in 3.5 hours, ends in 6h)
        (210, 360),
    ]
    
    for i, cat_info in enumerate(selected_cats):
        event_id = f"evt_{uuid.uuid4().hex[:8]}"
        title, desc, loc_name = random.choice(cat_info["templates"])
        
        # Add slight variation to title if duplicate
        if any(e["title"] == title for e in created_events):
            title = f"{title} (Vol. {random.randint(2, 5)})"
            
        lat, lon = generate_random_coords(center_lat, center_lon, max_radius_km=random.uniform(0.3, 3.8))
        
        # Timing
        start_offset_min, duration_min = random.choice(time_scenarios)
        start_time = now + timedelta(minutes=start_offset_min)
        end_time = start_time + timedelta(minutes=duration_min)
        
        attendees = random.randint(3, 48)
        creator = random.choice([
            "Alex K.", "Maya Lin", "Coach Dan", "Sam & Friends",
            "Campus Art Club", "Chef Marco", "City Sounds Crew", "Sarah P."
        ])
        
        cursor.execute("""
            INSERT OR REPLACE INTO events 
            (id, title, description, category, emoji, latitude, longitude, location_name, starts_at, ends_at, attendees, creator_name, tags, is_demo, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
        """, (
            event_id,
            title,
            desc,
            cat_info["category"],
            cat_info["emoji"],
            lat,
            lon,
            loc_name,
            start_time.strftime("%Y-%m-%dT%H:%M:%S"),
            end_time.strftime("%Y-%m-%dT%H:%M:%S"),
            attendees,
            creator,
            f"#{cat_info['category']} #local #popup",
            now.strftime("%Y-%m-%dT%H:%M:%S")
        ))
        
        created_events.append({
            "id": event_id,
            "title": title,
            "category": cat_info["category"],
            "emoji": cat_info["emoji"],
            "latitude": lat,
            "longitude": lon,
            "location_name": loc_name,
            "starts_at": start_time.strftime("%Y-%m-%dT%H:%M:%S"),
            "ends_at": end_time.strftime("%Y-%m-%dT%H:%M:%S"),
            "attendees": attendees,
            "creator_name": creator
        })
        
    conn.commit()
    conn.close()
    return created_events

BANGALORE_HUBS = [
    {"id": "indiranagar", "name": "Indiranagar", "lat": 12.9784, "lon": 77.6408},
    {"id": "koramangala", "name": "Koramangala", "lat": 12.9352, "lon": 77.6245},
    {"id": "mg_road", "name": "Church Street / MG Road", "lat": 12.9756, "lon": 77.6066},
    {"id": "hsr_layout", "name": "HSR Layout", "lat": 12.9121, "lon": 77.6446},
    {"id": "jayanagar", "name": "Jayanagar", "lat": 12.9308, "lon": 77.5838},
    {"id": "malleshwaram", "name": "Malleshwaram", "lat": 13.0031, "lon": 77.5703},
    {"id": "whitefield", "name": "Whitefield", "lat": 12.9698, "lon": 77.7499},
    {"id": "jp_nagar", "name": "JP Nagar", "lat": 12.9063, "lon": 77.5857},
]

def seed_all_bangalore_areas(force: bool = False):
    """Ensure all prominent Bangalore neighborhoods have active, local temporary events."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM events WHERE latitude BETWEEN 12.8 AND 13.2 AND longitude BETWEEN 77.4 AND 77.85")
    blr_count = cursor.fetchone()[0]
    conn.close()

    total_seeded = 0
    if force or blr_count < 45:
        for hub in BANGALORE_HUBS:
            events = seed_events_around(hub["lat"], hub["lon"], count=6)
            total_seeded += len(events)
    return total_seeded
