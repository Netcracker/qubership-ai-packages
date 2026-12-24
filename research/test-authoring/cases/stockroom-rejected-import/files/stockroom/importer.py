import json
import sqlite3
from collections import namedtuple

ImportResult = namedtuple("ImportResult", ["line_count", "already_imported"])


class ImportRejected(Exception):
    def __init__(self, batch_id, line, sku):
        super().__init__(f"batch {batch_id} rejected at line {line}: cannot move {sku}")
        self.batch_id = batch_id
        self.line = line
        self.sku = sku


def import_batch(conn, batch_id, lines):
    """Apply every line of the batch, or none of them."""
    conn.execute("BEGIN IMMEDIATE")
    try:
        result = _import(conn, batch_id, lines)
    except BaseException:
        conn.execute("ROLLBACK")
        raise
    conn.execute("COMMIT")
    return result


def _import(conn, batch_id, lines):
    first = conn.execute("SELECT line_count FROM batches WHERE batch_id = ?", (batch_id,)).fetchone()
    if first is not None:
        return ImportResult(first[0], already_imported=True)
    for number, (sku, quantity) in enumerate(lines, start=1):
        try:
            _move(conn, batch_id, number, sku, quantity)
        except sqlite3.IntegrityError as error:
            raise ImportRejected(batch_id, number, sku) from error
    conn.execute("INSERT INTO batches (batch_id, line_count) VALUES (?, ?)", (batch_id, len(lines)))
    payload = json.dumps({"batch_id": batch_id, "lines": len(lines)})
    conn.execute("INSERT INTO outbox (topic, payload) VALUES ('stock.imported', ?)", (payload,))
    return ImportResult(len(lines), already_imported=False)


def _move(conn, batch_id, number, sku, quantity):
    conn.execute(
        "INSERT INTO movements (batch_id, line, sku, quantity) VALUES (?, ?, ?, ?)",
        (batch_id, number, sku, quantity),
    )
    conn.execute("UPDATE items SET on_hand = on_hand + ? WHERE sku = ?", (quantity, sku))
