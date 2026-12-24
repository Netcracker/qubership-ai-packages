# stockroom

`stockroom` keeps the stock of a warehouse in SQLite. `import_batch(conn, batch_id, lines)` applies a batch of
movements, each a pair of a SKU and a signed quantity, and queues one `stock.imported` message in the outbox. A batch
id that was applied is not applied again.

Run the tests with `python3 -m unittest discover -s tests -t .`.
