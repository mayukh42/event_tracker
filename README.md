# Events Tracker

A small Flask and SQLite application for recording events and understanding how event types are distributed.

## Major functionality

- **Home dashboard:** Shows a pie chart and legend with the count and percentage of `game`, `dev`, `tv`, and `misc` events across all records.
- **Event list:** Displays event names, types, timestamps, durations, and remarks.
- **Create events:** Captures a name, event type, timestamp, duration, and remarks.
- **Edit events:** Allows the name, duration, and remarks to be changed while preserving the original type and timestamp.
- **Filter and sort:** Filters the list by all time, today, this week, this month, or this year, and sorts by type, timestamp, or duration in ascending or descending order.
- **Persistent storage:** Stores events in SQLite and creates the database and table automatically on startup.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

On Windows, activate the virtual environment with `.venv\Scripts\activate` instead. The app is available at `http://127.0.0.1:5000`.

The SQLite database is stored at `instance/events.sqlite`.

## Run with Docker Compose

```bash
docker compose up --build
```

Open `http://localhost:5000`. Docker Compose persists event data in the `event_data` volume.

## Project structure

- `app.py` — Flask application setup and route registration
- `handlers/` — route handlers, including the dashboard and event management
- `db.py` — SQLite connection and initialization helpers
- `schema.sql` — database schema
- `templates/` — HTML templates
- `static/styles.css` — application styling
