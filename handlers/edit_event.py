from flask import abort, render_template

from constants import EVENT_TYPES
from db import get_db

EDITABLE_EVENT_FIELDS = ("name", "duration", "remarks")


def edit_event(event_id):
    row = get_db().execute(
        "SELECT * FROM events WHERE id = ?",
        (event_id,),
    ).fetchone()

    if row is None:
        abort(404)

    # Only these fields are editable after creation. Type and timestamp are
    # included for read-only display and are preserved by save_event.
    event = {field: row[field] for field in EDITABLE_EVENT_FIELDS}
    event["type"] = row["type"]

    # Convert SQLite's "YYYY-MM-DD HH:MM:SS" format for datetime-local.
    event["timestamp"] = row["timestamp"].replace(" ", "T")

    return render_template(
        "event_edit.html",
        event=event,
        event_id=event_id,
        types=EVENT_TYPES,
    )
