from datetime import datetime

from flask import render_template

from constants import EVENT_TYPES


def new_event():
    event = {
        "name": "",
        "type": "misc",
        "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M"),
        "duration": "",
        "remarks": "",
    }

    return render_template(
        "event_edit.html",
        event=event,
        event_id=None,
        types=EVENT_TYPES,
    )
