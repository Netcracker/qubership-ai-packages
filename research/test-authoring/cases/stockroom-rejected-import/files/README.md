# stockroom

`stockroom` keeps the stock of a warehouse in SQLite. `import_batch(conn, batch_id, lines)` applies a batch of
movements, each a pair of a SKU and a signed quantity.

- A batch is applied whole or not at all. A line that names an unknown SKU, or takes more than is on hand, rejects the
  batch with `ImportRejected`, which carries the batch id, the number of the first such line, counted from 1, and its
  SKU.
- After a rejection the stock, the movements, and the outbox are as they were before the call, other connections can
  write, and a corrected batch can be sent under the same id.
- A batch id that was applied is not applied again: the call returns the result of the first import, with
  `already_imported` set, and changes nothing.
- Each applied batch queues one `stock.imported` message in the outbox, in the transaction that applies the batch.

`connect` returns a connection in autocommit mode; call `import_batch` outside a transaction.

Run the tests with `python3 -m unittest discover -s tests -t .`.
