import math
from datetime import datetime

from flask import abort, redirect, render_template, request, url_for

from constants import EVENT_TYPES
from db import get_db


def save_event():
    event_id = request.form.get("event_id", type=int)
    db = get_db()
    existing_event = None

    if event_id is not None:
        existing_event = db.execute(
            "SELECT * FROM events WHERE id = ?",
            (event_id,),
        ).fetchone()

        if existing_event is None:
            abort(404)

    name = request.form.get("name", "").strip()
    raw_duration = request.form.get("duration", "").strip()
    remarks = request.form.get("remarks", "").strip()

    errors = []

    if not name:
        errors.append("Event name is required.")

    duration_value = None
    try:
        duration_value = float(raw_duration)
        if (
            not math.isfinite(duration_value)
            or duration_value < 0
            or duration_value > 12.0
        ):
            raise ValueError
    except ValueError:
        errors.append("Duration must be a number between 0 and 12.0.")

    timestamp_value = None

    if existing_event is None:
        # New events can define every field.
        event_type = request.form.get("type", "")
        raw_timestamp = request.form.get("timestamp", "").strip()

        if event_type not in EVENT_TYPES:
            errors.append("Please select a valid event type.")

        if not raw_timestamp:
            errors.append("Timestamp is required.")
        else:
            try:
                parsed_timestamp = datetime.fromisoformat(raw_timestamp)
                timestamp_value = parsed_timestamp.strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            except ValueError:
                errors.append("Timestamp must be a valid date and time.")
    else:
        # Existing events retain their original type and timestamp.
        event_type = existing_event["type"]
        timestamp_value = existing_event["timestamp"]
        raw_timestamp = timestamp_value.replace(" ", "T")

    event = {
        "name": name,
        "type": event_type,
        "timestamp": raw_timestamp,
        "duration": raw_duration,
        "remarks": remarks,
    }

    if errors:
        return render_template(
            "event_edit.html",
            event=event,
            event_id=event_id,
            types=EVENT_TYPES,
            errors=errors,
        ), 400

    if event_id is None:
        db.execute(
            """
            INSERT INTO events (name, type, timestamp, duration, remarks)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                name,
                event_type,
                timestamp_value,
                duration_value,
                remarks,
            ),
        )
    else:
        # Only these fields may be changed after creation.
        db.execute(
            """
            UPDATE events
            SET name = ?, duration = ?, remarks = ?
            WHERE id = ?
            """,
            (name, duration_value, remarks, event_id),
        )

    db.commit()
    return redirect(url_for("list_events"))
