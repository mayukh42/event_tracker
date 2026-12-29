CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    type TEXT NOT NULL CHECK (
        type IN ('game', 'dev', 'tv', 'misc')
    ),
    timestamp TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    duration REAL NOT NULL,
    remarks TEXT NOT NULL DEFAULT ''
);
