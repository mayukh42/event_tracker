import os
import tempfile
import unittest

from app import app
from db import get_db, init_db


class EventFormTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        app.config.update(
            TESTING=True,
            DATABASE=os.path.join(self.temp_dir.name, "events-test.sqlite"),
        )
        with app.app_context():
            init_db()
        self.client = app.test_client()

    def new_event_form(self, duration):
        return {
            "name": "Test event",
            "type": "misc",
            "timestamp": "2026-01-02T03:04:05",
            "duration": duration,
            "remarks": "Test remarks",
        }

    def update_event_form(self, event_id, duration):
        return {
            "event_id": event_id,
            "name": "Updated event",
            "duration": duration,
            "remarks": "Updated remarks",
        }

    def insert_event(self, duration=4.5):
        with app.app_context():
            db = get_db()
            cursor = db.execute(
                """
                INSERT INTO events (name, type, timestamp, duration, remarks)
                VALUES (?, ?, ?, ?, ?)
                """,
                ("Original event", "game", "2026-01-02 03:04:05", duration, ""),
            )
            db.commit()
            return cursor.lastrowid

    def get_events(self):
        with app.app_context():
            return get_db().execute(
                "SELECT * FROM events ORDER BY id"
            ).fetchall()

    def test_new_and_edit_forms_have_duration_limits(self):
        event_id = self.insert_event()

        for url in ("/events/new", f"/events/{event_id}/edit"):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                self.assertIn(b'min="0"', response.data)
                self.assertIn(b'max="12.0"', response.data)

    def test_create_accepts_duration_at_upper_bound(self):
        response = self.client.post(
            "/events/save",
            data=self.new_event_form("12.0"),
        )

        self.assertEqual(response.status_code, 302)
        events = self.get_events()
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["duration"], 12.0)

    def test_create_rejects_duration_above_upper_bound(self):
        response = self.client.post(
            "/events/save",
            data=self.new_event_form("12.01"),
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn(
            b"Duration must be a number between 0 and 12.0.",
            response.data,
        )
        self.assertEqual(self.get_events(), [])

    def test_update_accepts_duration_at_upper_bound(self):
        event_id = self.insert_event()

        response = self.client.post(
            "/events/save",
            data=self.update_event_form(event_id, "12.0"),
        )

        self.assertEqual(response.status_code, 302)
        events = self.get_events()
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["duration"], 12.0)
        self.assertEqual(events[0]["name"], "Updated event")

    def test_update_rejects_duration_above_upper_bound(self):
        event_id = self.insert_event(duration=4.5)

        response = self.client.post(
            "/events/save",
            data=self.update_event_form(event_id, "12.01"),
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn(
            b"Duration must be a number between 0 and 12.0.",
            response.data,
        )
        event = self.get_events()[0]
        self.assertEqual(event["duration"], 4.5)
        self.assertEqual(event["name"], "Original event")


if __name__ == "__main__":
    unittest.main()
