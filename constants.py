"""Shared constants for the event tracker application."""

EVENT_TYPES = ("game", "dev", "tv", "misc")

# Whitelisting sort fields prevents SQL injection through sort parameters.
SORT_COLUMNS = {
    "type": "type",
    "timestamp": "timestamp",
    "duration": "duration",
}
