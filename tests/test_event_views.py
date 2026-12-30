import os
import tempfile
import unittest
from datetime import datetime, timedelta

from app import app
from db import get_db, init_db


class EventViewTests(unittest.TestCase):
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

    def insert_event(
        self,
        name,
        event_type="misc",
        timestamp="2026-01-02 03:04:05",
        duration=1.0,
    ):
        with app.app_context():
            db = get_db()
            db.execute(
                """
                INSERT INTO events (name, type, timestamp, duration, remarks)
                VALUES (?, ?, ?, ?, '')
                """,
                (name, event_type, timestamp, duration),
            )
            db.commit()

    def insert_sorting_events(self):
        self.insert_event(
            "Game event",
            event_type="game",
            timestamp="2026-01-02 03:04:05",
            duration=2.0,
        )
        self.insert_event(
            "Dev event",
            event_type="dev",
            timestamp="2026-01-03 03:04:05",
            duration=3.0,
        )
        self.insert_event(
            "Misc event",
            event_type="misc",
            timestamp="2026-01-01 03:04:05",
            duration=1.0,
        )

    def assert_name_order(self, response, expected_names):
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        positions = [html.index(name) for name in expected_names]
        self.assertEqual(positions, sorted(positions))

    def test_empty_dashboard_shows_empty_chart(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn("0 total events", html)
        self.assertIn("No events yet. Add an event to see the distribution.", html)
        self.assertIn("0 (0.0%)", html)

    def test_dashboard_shows_counts_and_percentages(self):
        self.insert_event("Game one", event_type="game")
        self.insert_event("Game two", event_type="game")
        self.insert_event("Dev event", event_type="dev")
        self.insert_event("TV event", event_type="tv")

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn("4 total events", html)
        self.assertIn("<strong>2 (50.0%)</strong>", html)
        self.assertIn("<strong>1 (25.0%)</strong>", html)
        self.assertIn("<strong>0 (0.0%)</strong>", html)

    def test_dashboard_uses_full_circle_for_one_event_type(self):
        self.insert_event("Game one", event_type="game")
        self.insert_event("Game two", event_type="game")

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn("2 total events", html)
        self.assertIn("<strong>2 (100.0%)</strong>", html)
        self.assertIn("<circle", html)
        self.assertNotIn("<path", html)

    def test_date_filters_include_current_period_and_exclude_old_events(self):
        now = datetime.now()
        week_start = (now - timedelta(days=now.weekday())).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        month_start = now.replace(
            day=1, hour=0, minute=0, second=0, microsecond=0
        )
        year_start = now.replace(
            month=1, day=1, hour=0, minute=0, second=0, microsecond=0
        )
        old_timestamp = datetime(now.year - 1, 1, 1)

        events = (
            ("Recent event", now),
            ("Week event", week_start),
            ("Month event", month_start),
            ("Year event", year_start),
            ("Old event", old_timestamp),
        )
        for name, timestamp in events:
            self.insert_event(name, timestamp=timestamp.strftime("%Y-%m-%d %H:%M:%S"))

        cases = (
            ("/events", "Recent event"),
            ("/events?filter=all", None),
            ("/events?filter=week", "Week event"),
            ("/events?filter=month", "Month event"),
            ("/events?filter=year", "Year event"),
        )
        for url, required_event in cases:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                html = response.get_data(as_text=True)
                self.assertIn("Recent event", html)
                if required_event is not None:
                    self.assertIn(required_event, html)
                if url == "/events?filter=all":
                    self.assertIn("Old event", html)
                else:
                    self.assertNotIn("Old event", html)

    def test_list_sorting_for_each_column_and_direction(self):
        self.insert_sorting_events()
        cases = (
            ("type", "asc", ("Dev event", "Game event", "Misc event")),
            ("type", "desc", ("Misc event", "Game event", "Dev event")),
            ("timestamp", "asc", ("Misc event", "Game event", "Dev event")),
            ("timestamp", "desc", ("Dev event", "Game event", "Misc event")),
            ("duration", "asc", ("Misc event", "Game event", "Dev event")),
            ("duration", "desc", ("Dev event", "Game event", "Misc event")),
        )

        for sort, direction, expected_names in cases:
            with self.subTest(sort=sort, direction=direction):
                response = self.client.get(
                    "/events",
                    query_string={
                        "filter": "all",
                        "sort": sort,
                        "direction": direction,
                    },
                )
                self.assert_name_order(response, expected_names)

    def test_invalid_sort_and_direction_use_defaults(self):
        self.insert_sorting_events()

        response = self.client.get(
            "/events",
            query_string={
                "filter": "all",
                "sort": "not-a-column",
                "direction": "not-a-direction",
            },
        )

        self.assert_name_order(
            response, ("Dev event", "Game event", "Misc event")
        )

    def test_missing_events_return_404(self):
        edit_response = self.client.get("/events/999/edit")
        save_response = self.client.post(
            "/events/save", data={"event_id": "999"}
        )

        self.assertEqual(edit_response.status_code, 404)
        self.assertEqual(save_response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
