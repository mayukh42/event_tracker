import os

from flask import Flask

from constants import EVENT_TYPES, SORT_COLUMNS
from db import close_db, get_db, init_db
from handlers.edit_event import edit_event
from handlers.index import index
from handlers.list_events import list_events
from handlers.new_event import new_event
from handlers.save_event import save_event

app = Flask(__name__, instance_relative_config=True)
app.config.from_mapping(
    DATABASE=os.path.join(app.instance_path, "events.sqlite")
)
os.makedirs(app.instance_path, exist_ok=True)

app.teardown_appcontext(close_db)

# Keep the original endpoint names so existing url_for calls continue to work.
app.add_url_rule("/", endpoint="index", view_func=index)
app.add_url_rule("/events", endpoint="list_events", view_func=list_events)
app.add_url_rule("/events/new", endpoint="new_event", view_func=new_event)
app.add_url_rule(
    "/events/<int:event_id>/edit",
    endpoint="edit_event",
    view_func=edit_event,
)
app.add_url_rule(
    "/events/save",
    endpoint="save_event",
    view_func=save_event,
    methods=["POST"],
)

# Create the database and table if they do not already exist.
with app.app_context():
    init_db()


if __name__ == "__main__":
    app.run(debug=True)
