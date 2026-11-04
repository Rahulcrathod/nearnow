"""
Automated unit tests for NearNow backend & database logic.
"""

import unittest
from backend.database import init_db, get_db, haversine_distance
from backend.seeder import seed_events_around
from fastapi.testclient import TestClient
from backend.app import app

class TestNearNow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()
        cls.client = TestClient(app)

    def test_haversine_distance(self):
        # Distance between Connaught Place (28.6304, 77.2177) and India Gate (28.6129, 77.2295) is approx 2.2 km
        d = haversine_distance(28.6304, 77.2177, 28.6129, 77.2295)
        self.assertGreater(d, 1.8)
        self.assertLess(d, 2.7)

    def test_seeder_and_query(self):
        center_lat, center_lng = 28.6304, 77.2177
        seeded = seed_events_around(center_lat, center_lng, count=6)
        self.assertEqual(len(seeded), 6)

        # Query events within 10 km
        res = self.client.get(f"/api/events?lat={center_lat}&lng={center_lng}&radius_km=10")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("events", data)
        self.assertGreaterEqual(len(data["events"]), 1)

    def test_create_and_attend_event(self):
        payload = {
            "title": "Acoustic Sunset Jam",
            "description": "Chill guitar vibes by the lake",
            "category": "live_music",
            "emoji": "🎸",
            "latitude": 28.6310,
            "longitude": 77.2180,
            "location_name": "Central Park Steps",
            "starts_at": "2026-09-15T18:00:00",
            "ends_at": "2026-09-15T21:00:00",
            "creator_name": "Sarah P."
        }
        res = self.client.post("/api/events", json=payload)
        self.assertEqual(res.status_code, 200)
        created = res.json()
        self.assertEqual(created["title"], "Acoustic Sunset Jam")
        self.assertEqual(created["attendees"], 1)

        event_id = created["id"]
        # RSVP Attend
        attend_res = self.client.post(f"/api/events/{event_id}/attend")
        self.assertEqual(attend_res.status_code, 200)
        self.assertEqual(attend_res.json()["attendees"], 2)

    def test_categories_endpoint(self):
        res = self.client.get("/api/categories")
        self.assertEqual(res.status_code, 200)
        cats = res.json()
        cat_ids = [c["id"] for c in cats]
        self.assertIn("live_music", cat_ids)
        self.assertIn("sports", cat_ids)
        self.assertIn("market", cat_ids)
        self.assertIn("food", cat_ids)

    def test_static_serving(self):
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        self.assertIn("NearNow", res.text)

if __name__ == "__main__":
    unittest.main()
