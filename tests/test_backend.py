"""
Automated unit, integration, and security tests for NearNow.
Runs against an isolated temporary SQLite database so live data/nearnow.db is untouched.
"""

import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from backend import auth, database
from backend.app import app
from backend.seeder import seed_events_around


class TestNearNowSecurity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmpdir = tempfile.TemporaryDirectory()
        cls._orig_db_path = database.DB_PATH
        database.DB_PATH = Path(cls._tmpdir.name) / "test_nearnow.db"
        database.init_db()
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        database.DB_PATH = cls._orig_db_path
        cls._tmpdir.cleanup()

    def setUp(self):
        auth.rate_limiter.reset()

    def _register(self, client: TestClient, email: str, name: str, password: str):
        return client.post(
            "/api/auth/register",
            json={"email": email, "display_name": name, "password": password},
        )

    def _csrf_headers(self, res):
        return {"X-CSRF-Token": res.json()["csrf_token"]}

    # --- Existing Core Tests ---
    def test_haversine_distance(self):
        d = database.haversine_distance(28.6304, 77.2177, 28.6129, 77.2295)
        self.assertGreater(d, 1.8)
        self.assertLess(d, 2.7)

    def test_seeder_and_query(self):
        seeded = seed_events_around(12.9784, 77.6408, count=6)
        self.assertEqual(len(seeded), 6)
        res = self.client.get("/api/events?lat=12.9784&lng=77.6408&radius_km=10")
        self.assertEqual(res.status_code, 200)
        self.assertGreaterEqual(res.json()["count"], 1)

    def test_categories_endpoint(self):
        res = self.client.get("/api/categories")
        self.assertEqual(res.status_code, 200)
        ids = [c["id"] for c in res.json()]
        for expected in ("live_music", "sports", "market", "food"):
            self.assertIn(expected, ids)

    def test_static_serving_and_security_headers(self):
        # Unauthenticated root serves the split-screen Auth page
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        self.assertIn("NearNow", res.text)
        self.assertIn("login-form", res.text)
        self.assertEqual(res.headers.get("X-Content-Type-Options"), "nosniff")
        self.assertEqual(res.headers.get("X-Frame-Options"), "DENY")

        # Unauthenticated /app redirects to /
        res_app = self.client.get("/app", follow_redirects=False)
        self.assertEqual(res_app.status_code, 302)
        self.assertEqual(res_app.headers.get("location"), "/")

        # Authenticated / and /app both serve the main map dashboard
        authed = TestClient(app)
        self._register(authed, "homegate@example.com", "Gate User", "G@te!Pass#2026")
        res_home_auth = authed.get("/")
        self.assertEqual(res_home_auth.status_code, 200)
        self.assertIn("Indiranagar", res_home_auth.text)
        self.assertIn("events-feed-container", res_home_auth.text)
        res_app_auth = authed.get("/app")
        self.assertEqual(res_app_auth.status_code, 200)
        self.assertIn("events-feed-container", res_app_auth.text)
        # Signed-in user visiting /login redirects to /app
        res_login_auth = authed.get("/login", follow_redirects=False)
        self.assertEqual(res_login_auth.status_code, 302)
        self.assertEqual(res_login_auth.headers.get("location"), "/app")

    # --- Password Policy & Scrypt Hashing ---
    def test_weak_password_rejected(self):
        for bad_pw in ("short1!", "alllowercase1!", "ALLUPPERCASE1!", "NoDigitsHere!", "NoSpecialChar1"):
            r = self._register(self.client, "weak@example.com", "Weak User", bad_pw)
            self.assertEqual(r.status_code, 422, f"Expected 422 for {bad_pw}")

    def test_scrypt_hash_is_salted_and_verifies(self):
        h1 = auth.hash_password("Str0ng!Pass#99")
        h2 = auth.hash_password("Str0ng!Pass#99")
        self.assertNotEqual(h1, h2)
        self.assertTrue(h1.startswith("scrypt$16384$8$1$"))
        self.assertTrue(auth.verify_password("Str0ng!Pass#99", h1))
        self.assertFalse(auth.verify_password("Wrong!Pass#99", h1))

    # --- Auth Guard, CSRF, RBAC, IDOR & Server-side RSVP ---
    def test_unauthenticated_mutations_blocked(self):
        anon = TestClient(app)
        self.assertEqual(anon.get("/api/auth/me").status_code, 401)
        self.assertEqual(
            anon.post("/api/events", json={
                "title": "Unauth Event", "category": "live_music",
                "latitude": 12.9784, "longitude": 77.6408,
                "location_name": "Park",
                "starts_at": "2026-12-28T18:00:00", "ends_at": "2026-12-28T20:00:00",
            }).status_code,
            401,
        )
        self.assertEqual(anon.post("/api/events/evt_fake/attend").status_code, 401)
        self.assertEqual(
            anon.post("/api/events/seed", json={"latitude": 12.97, "longitude": 77.64, "count": 5}).status_code,
            401,
        )

    def test_full_auth_csrf_idor_rsvp_and_session_lifecycle(self):
        alice = TestClient(app)
        bob = TestClient(app)

        # Register Alice (first user)
        r_alice = self._register(alice, "alice@example.com", "Alice K", "Al1ce!Strong#2026")
        self.assertEqual(r_alice.status_code, 201)
        self.assertEqual(r_alice.json()["user"]["role"], "user")
        self.assertEqual(r_alice.headers.get("Cache-Control"), "no-store, no-cache, must-revalidate, private")
        # Duplicate email rejected with 409
        self.assertEqual(self._register(alice, "ALICE@example.com", "Alice Dup", "Al1ce!Strong#2026").status_code, 409)

        # Raw session token must NOT be stored plaintext in DB
        conn = database.get_db()
        stored = conn.execute("SELECT token_hash FROM sessions").fetchone()["token_hash"]
        conn.close()
        self.assertNotEqual(stored, alice.cookies.get("nearnow_session"))
        self.assertEqual(len(stored), 64)  # SHA-256 hex

        # Cookie mutation WITHOUT X-CSRF-Token must be blocked (403)
        event_payload = {
            "title": "Indiranagar Acoustic Jam",
            "description": "Live guitars",
            "category": "live_music",
            "latitude": 12.9784,
            "longitude": 77.6408,
            "location_name": "12th Main Courtyard",
            "starts_at": "2026-12-28T18:00:00",
            "ends_at": "2026-12-28T21:00:00",
        }
        self.assertEqual(alice.post("/api/events", json=event_payload).status_code, 403)

        # With valid X-CSRF-Token: succeeds & binds creator identity server-side
        alice_hdrs = self._csrf_headers(r_alice)
        r_evt = alice.post("/api/events", json=event_payload, headers=alice_hdrs)
        self.assertEqual(r_evt.status_code, 200)
        evt = r_evt.json()
        evt_id = evt["id"]
        self.assertEqual(evt["creator_name"], "Alice K")
        self.assertEqual(evt["attendees"], 1)
        self.assertTrue(evt["is_owner"])

        # Non-admin user cannot call /api/events/seed (403 RBAC)
        r_seed = alice.post(
            "/api/events/seed",
            json={"latitude": 12.97, "longitude": 77.64, "count": 5},
            headers=alice_hdrs,
        )
        self.assertEqual(r_seed.status_code, 403)

        # Register Bob
        r_bob = self._register(bob, "bob@example.com", "Bob M", "B0b!Secure#2026")
        self.assertEqual(r_bob.status_code, 201)
        bob_hdrs = self._csrf_headers(r_bob)

        # IDOR defense: Bob CANNOT edit or delete Alice's event
        self.assertEqual(bob.put(f"/api/events/{evt_id}", json={"title": "Hacked"}, headers=bob_hdrs).status_code, 403)
        self.assertEqual(bob.delete(f"/api/events/{evt_id}", headers=bob_hdrs).status_code, 403)

        # Server-side RSVP deduplication: Bob attends twice → count increments ONLY once
        r1 = bob.post(f"/api/events/{evt_id}/attend", headers=bob_hdrs)
        r2 = bob.post(f"/api/events/{evt_id}/attend", headers=bob_hdrs)
        self.assertEqual(r1.json()["attendees"], 2)
        self.assertEqual(r2.json()["attendees"], 2)

        # Cancel RSVP decrements back to 1
        r_del_rsvp = bob.delete(f"/api/events/{evt_id}/attend", headers=bob_hdrs)
        self.assertEqual(r_del_rsvp.json()["attendees"], 1)
        self.assertFalse(r_del_rsvp.json()["is_user_going"])

        # Alice edits & deletes her own event
        self.assertEqual(alice.put(f"/api/events/{evt_id}", json={"title": "Updated Jam"}, headers=alice_hdrs).status_code, 200)
        self.assertEqual(alice.delete(f"/api/events/{evt_id}", headers=alice_hdrs).status_code, 200)

        # Password change rotates session & revokes old token
        old_bob_cookie = bob.cookies.get("nearnow_session")
        r_cpw = bob.post(
            "/api/auth/change-password",
            json={"current_password": "B0b!Secure#2026", "new_password": "B0b!NewStrong#99"},
            headers=bob_hdrs,
        )
        self.assertEqual(r_cpw.status_code, 200)
        # Reusing old revoked token fails with 401
        stale = TestClient(app)
        self.assertEqual(
            stale.get("/api/auth/me", headers={"Authorization": f"Bearer {old_bob_cookie}"}).status_code,
            401,
        )

        # Logout revokes current session
        bob_new_hdrs = self._csrf_headers(r_cpw)
        self.assertEqual(bob.post("/api/auth/logout", headers=bob_new_hdrs).status_code, 200)
        self.assertEqual(bob.get("/api/auth/me").status_code, 401)

    def test_account_lockout_and_audit_log(self):
        c = TestClient(app)
        r = self._register(c, "locktest@example.com", "Lock User", "L0ck!Test#2026")
        self.assertEqual(r.status_code, 201)

        # 5 consecutive wrong passwords lock the account
        for i in range(4):
            res = c.post("/api/auth/login", json={"email": "locktest@example.com", "password": "WrongPassword1!"})
            self.assertEqual(res.status_code, 401)
        res_lock = c.post("/api/auth/login", json={"email": "locktest@example.com", "password": "WrongPassword1!"})
        self.assertEqual(res_lock.status_code, 429)

        # Even correct password is rejected while locked
        res_still = c.post("/api/auth/login", json={"email": "locktest@example.com", "password": "L0ck!Test#2026"})
        self.assertEqual(res_still.status_code, 429)

        # Verify audit log captured lock event without storing raw email
        conn = database.get_db()
        log_row = conn.execute(
            "SELECT event_type, email_hash FROM auth_audit_log WHERE event_type = 'account_locked' ORDER BY id DESC LIMIT 1"
        ).fetchone()
        conn.close()
        self.assertIsNotNone(log_row)
        self.assertNotIn("@", log_row["email_hash"])

    def test_bearer_mode_for_api_clients(self):
        c = TestClient(app)
        r = c.post(
            "/api/auth/register",
            json={"email": "api@example.com", "display_name": "API User", "password": "Ap1!Client#2026"},
            headers={"X-Auth-Mode": "bearer"},
        )
        self.assertEqual(r.status_code, 201)
        tok = r.json()["token"]
        self.assertIsNotNone(tok)

        # Bearer token works without CSRF header
        pure = TestClient(app)
        me = pure.get("/api/auth/me", headers={"Authorization": f"Bearer {tok}"})
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.json()["user"]["email"], "api@example.com")

    # --- Anti-Fake, GPS Check-in, Reporting & Admin Moderation ---
    def test_anti_spam_event_rules(self):
        u = TestClient(app)
        r = self._register(u, "spamcheck@example.com", "Spam Tester", "Sp@m!Test#2026")
        hdrs = self._csrf_headers(r)

        # >24h duration rejected
        r_long = u.post("/api/events", json={
            "title": "Week Long Popup", "category": "market",
            "latitude": 12.9784, "longitude": 77.6408, "location_name": "100ft Rd",
            "starts_at": "2026-12-28T10:00:00", "ends_at": "2026-12-30T10:00:00",
        }, headers=hdrs)
        self.assertEqual(r_long.status_code, 422)

        # Suspicious shortened scam URL rejected
        r_scam = u.post("/api/events", json={
            "title": "Free Concert bit.ly/scam123", "category": "live_music",
            "latitude": 12.9784, "longitude": 77.6408, "location_name": "Plaza",
            "starts_at": "2026-12-28T18:00:00", "ends_at": "2026-12-28T20:00:00",
        }, headers=hdrs)
        self.assertEqual(r_scam.status_code, 422)

        # Valid event succeeds, duplicate rejected with 409
        base = {
            "title": "Unique Turf Game", "category": "sports",
            "latitude": 12.9784, "longitude": 77.6408, "location_name": "Koramangala Turf",
            "starts_at": "2026-12-28T18:00:00", "ends_at": "2026-12-28T20:00:00",
        }
        self.assertEqual(u.post("/api/events", json=base, headers=hdrs).status_code, 200)
        self.assertEqual(u.post("/api/events", json=base, headers=hdrs).status_code, 409)

        # Unverified daily cap: 4 more allowed (total 5), 6th blocked with 429
        for i in range(2, 6):
            p = dict(base, title=f"Unique Turf Game {i}")
            self.assertEqual(u.post("/api/events", json=p, headers=hdrs).status_code, 200)
        r_cap = u.post("/api/events", json=dict(base, title="Unique Turf Game 6"), headers=hdrs)
        self.assertEqual(r_cap.status_code, 429)

    def test_gps_checkin_and_verified_live_badge(self):
        # Create 3 distinct users
        clients, hdrs = [], []
        for idx in range(3):
            c = TestClient(app)
            r = self._register(c, f"chk{idx}@example.com", f"Checker {idx}", "Chk!Pass#2026")
            clients.append(c)
            hdrs.append(self._csrf_headers(r))

        r_evt = clients[0].post("/api/events", json={
            "title": "Live Busking Indiranagar", "category": "live_music",
            "latitude": 12.9784, "longitude": 77.6408, "location_name": "12th Main",
            "starts_at": "2026-12-28T17:00:00", "ends_at": "2026-12-28T20:00:00",
        }, headers=hdrs[0])
        evt_id = r_evt.json()["id"]

        # Far-away GPS (> 300m) rejected
        r_far = clients[0].post(f"/api/events/{evt_id}/checkin", json={"latitude": 12.9900, "longitude": 77.6600}, headers=hdrs[0])
        self.assertEqual(r_far.status_code, 400)

        # Within 300m accepted & deduplicated for user 0
        c1 = clients[0].post(f"/api/events/{evt_id}/checkin", json={"latitude": 12.9786, "longitude": 77.6409}, headers=hdrs[0])
        c1_dup = clients[0].post(f"/api/events/{evt_id}/checkin", json={"latitude": 12.9786, "longitude": 77.6409}, headers=hdrs[0])
        self.assertEqual(c1.status_code, 200)
        self.assertEqual(c1.json()["checkin_count"], 1)
        self.assertEqual(c1_dup.json()["checkin_count"], 1)
        self.assertEqual(c1.json()["trust_status"], "community")

        # Users 1 and 2 check in → upgrades to verified_live!
        clients[1].post(f"/api/events/{evt_id}/checkin", json={"latitude": 12.9785, "longitude": 77.6407}, headers=hdrs[1])
        c3 = clients[2].post(f"/api/events/{evt_id}/checkin", json={"latitude": 12.9783, "longitude": 77.6410}, headers=hdrs[2])
        self.assertEqual(c3.json()["checkin_count"], 3)
        self.assertEqual(c3.json()["trust_status"], "verified_live")

    def test_report_fake_autohide_and_admin_moderation(self):
        owner = TestClient(app)
        ro = self._register(owner, "host@example.com", "Event Host", "H0st!Pass#2026")
        oh = self._csrf_headers(ro)

        r_evt = owner.post("/api/events", json={
            "title": "Suspect Pop-up Test", "category": "market",
            "latitude": 12.9352, "longitude": 77.6245, "location_name": "Koramangala",
            "starts_at": "2026-12-28T17:00:00", "ends_at": "2026-12-28T20:00:00",
        }, headers=oh)
        evt_id = r_evt.json()["id"]

        # Self-report blocked
        self.assertEqual(owner.post(f"/api/events/{evt_id}/report", json={"reason": "fake_event"}, headers=oh).status_code, 400)
        # Non-admin blocked from moderation endpoint
        self.assertEqual(owner.get("/api/admin/moderation").status_code, 403)

        # 3 distinct reporters → auto-hide!
        reporters = []
        for idx in range(3):
            rep = TestClient(app)
            rr = self._register(rep, f"rep{idx}@example.com", f"Reporter {idx}", "Rep!Pass#2026")
            rh = self._csrf_headers(rr)
            res = rep.post(f"/api/events/{evt_id}/report", json={"reason": "fake_event", "details": f"note {idx}"}, headers=rh)
            self.assertEqual(res.status_code, 200)
            reporters.append((rep, rh, res.json()))

        # Report 1 & 2 flagged; Report 3 auto-hides
        self.assertEqual(reporters[0][2]["trust_status"], "flagged")
        self.assertFalse(reporters[0][2]["is_hidden"])
        self.assertTrue(reporters[2][2]["is_hidden"])
        self.assertEqual(reporters[2][2]["trust_status"], "hidden")

        # Hidden event disappears from regular user feed
        feed_user = reporters[0][0].get("/api/events?lat=12.9352&lng=77.6245&radius_km=2").json()
        self.assertFalse(any(e["id"] == evt_id for e in feed_user["events"]))

        # Promote an admin via DB (never via public HTTP)
        adm = TestClient(app)
        ra = self._register(adm, "mod@example.com", "Admin Mod", "Adm1n!Pass#2026")
        ah = self._csrf_headers(ra)
        conn = database.get_db()
        conn.execute("UPDATE users SET role = 'admin' WHERE email = 'mod@example.com'")
        conn.commit()
        conn.close()

        # Admin sees flagged event & restores it
        mod_data = adm.get("/api/admin/moderation").json()
        self.assertTrue(any(e["id"] == evt_id for e in mod_data["flagged_events"]))
        self.assertEqual(adm.post(f"/api/admin/events/{evt_id}/restore", headers=ah).status_code, 200)

        # Admin verifies host badge
        host_uid = ro.json()["user"]["id"]
        rv = adm.post(f"/api/admin/users/{host_uid}/verify", headers=ah)
        self.assertTrue(rv.json()["is_verified"])

        # Now host's restored event appears publicly with verified_host badge!
        feed_after = reporters[0][0].get("/api/events?lat=12.9352&lng=77.6245&radius_km=2").json()
        matched = [e for e in feed_after["events"] if e["id"] == evt_id]
        self.assertEqual(len(matched), 1)
        self.assertEqual(matched[0]["trust_status"], "verified_host")


if __name__ == "__main__":
    unittest.main()
