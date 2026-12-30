import math

from flask import render_template

from constants import EVENT_TYPES
from db import get_db

CHART_COLORS = {
    "game": "var(--color-chart-game)",
    "dev": "var(--color-chart-dev)",
    "tv": "var(--color-chart-tv)",
    "misc": "var(--color-chart-misc)",
}


def _pie_path(start_angle, end_angle):
    start_x = 100 + 100 * math.cos(start_angle)
    start_y = 100 + 100 * math.sin(start_angle)
    end_x = 100 + 100 * math.cos(end_angle)
    end_y = 100 + 100 * math.sin(end_angle)
    large_arc = int(end_angle - start_angle > math.pi)

    return (
        f"M 100 100 L {start_x:.3f} {start_y:.3f} "
        f"A 100 100 0 {large_arc} 1 {end_x:.3f} {end_y:.3f} Z"
    )


def index():
    rows = get_db().execute(
        "SELECT type, COUNT(*) AS count FROM events GROUP BY type"
    ).fetchall()
    counts = {event_type: 0 for event_type in EVENT_TYPES}
    for row in rows:
        if row["type"] in counts:
            counts[row["type"]] = row["count"]

    total_events = sum(counts.values())
    chart_data = []
    angle = -math.pi / 2

    for event_type in EVENT_TYPES:
        count = counts[event_type]
        percentage = count / total_events if total_events else 0
        segment = {
            "type": event_type,
            "count": count,
            "percentage": f"{percentage * 100:.1f}",
            "color": CHART_COLORS[event_type],
            "full_circle": bool(total_events) and count == total_events,
            "path": None,
        }

        if count:
            end_angle = angle + percentage * 2 * math.pi
            if not segment["full_circle"]:
                segment["path"] = _pie_path(angle, end_angle)
            angle = end_angle

        chart_data.append(segment)

    return render_template(
        "home.html",
        chart_data=chart_data,
        total_events=total_events,
    )
