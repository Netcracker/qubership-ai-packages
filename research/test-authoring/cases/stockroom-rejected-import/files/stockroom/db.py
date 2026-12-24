import sqlite3

SCHEMA = """
CREATE TABLE items (
    sku TEXT PRIMARY KEY,
    on_hand INTEGER NOT NULL CHECK (on_hand >= 0)
);
CREATE TABLE movements (
    batch_id TEXT NOT NULL,
    line INTEGER NOT NULL,
    sku TEXT NOT NULL REFERENCES items (sku),
    quantity INTEGER NOT NULL,
    PRIMARY KEY (batch_id, line)
);
CREATE TABLE batches (
    batch_id TEXT PRIMARY KEY,
    line_count INTEGER NOT NULL
);
CREATE TABLE outbox (
    id INTEGER PRIMARY KEY,
    topic TEXT NOT NULL,
    payload TEXT NOT NULL
);
"""


def connect(path, timeout=5.0):
    conn = sqlite3.connect(path, timeout=timeout, isolation_level=None)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_schema(conn):
    conn.executescript(SCHEMA)
