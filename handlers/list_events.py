from datetime import datetime, timedelta

from flask import render_template, request

from constants import SORT_COLUMNS
from db import get_db


def list_events():
    sort = request.args.get("sort", "timestamp")
    direction = request.args.get("direction", "desc")
    active_filter = request.args.get("filter", "today")

    if sort not in SORT_COLUMNS:
        sort = "timestamp"
    if direction not in ("asc", "desc"):
        direction = "desc"

    valid_filters = ("all", "today", "week", "month", "year")
    if active_filter not in valid_filters:
        active_filter = "today"

    today = datetime.now().replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0,
    )
    # Include the entire current day, but no future dates.
    end = today + timedelta(days=1)

    where_sql = ""
    query_params = ()

    if active_filter != "all":
        if active_filter == "today":
            start = today
        elif active_filter == "week":
            # Monday is weekday 0. On Monday, start == today.
            start = today - timedelta(days=today.weekday())
        elif active_filter == "month":
            start = today.replace(day=1)
        else:  # year
            start = today.replace(month=1, day=1)

        where_sql = """
            WHERE timestamp >= ?
              AND timestamp < ?
        """
        query_params = (
            start.strftime("%Y-%m-%d %H:%M:%S"),
            end.strftime("%Y-%m-%d %H:%M:%S"),
        )

    sort_column = SORT_COLUMNS[sort]

    events = get_db().execute(
        f"""
        SELECT id, name, type, timestamp, duration, remarks
        FROM events
        {where_sql}
        ORDER BY {sort_column} {direction.upper()}, id DESC
        """,
        query_params,
    ).fetchall()

    return render_template(
        "event_list.html",
        events=events,
        sort=sort,
        direction=direction,
        active_filter=active_filter,
    )
