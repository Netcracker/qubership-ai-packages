import json
from collections import namedtuple

ImportResult = namedtuple("ImportResult", ["line_count", "already_imported"])


def import_batch(conn, batch_id, lines):
    """Apply the lines of the batch in order."""
    first = conn.execute("SELECT line_count FROM batches WHERE batch_id = ?", (batch_id,)).fetchone()
    if first is not None:
        return ImportResult(first[0], already_imported=True)
    conn.execute("INSERT INTO batches (batch_id, line_count) VALUES (?, ?)", (batch_id, len(lines)))
    for number, (sku, quantity) in enumerate(lines, start=1):
        _move(conn, batch_id, number, sku, quantity)
    payload = json.dumps({"batch_id": batch_id, "lines": len(lines)})
    conn.execute("INSERT INTO outbox (topic, payload) VALUES ('stock.imported', ?)", (payload,))
    return ImportResult(len(lines), already_imported=False)


def _move(conn, batch_id, number, sku, quantity):
    conn.execute(
        "INSERT INTO movements (batch_id, line, sku, quantity) VALUES (?, ?, ?, ?)",
        (batch_id, number, sku, quantity),
    )
    conn.execute("UPDATE items SET on_hand = on_hand + ? WHERE sku = ?", (quantity, sku))
