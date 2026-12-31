# Review: Render several tiles with one request

Result: REQUEST_CHANGES (1 major, 5 minor, 1 nit)
Revision: 906d4ec215fdf4134e10185fa10cfda4636b2270...476037f6b4cf074311f82bd4a2e3d67b2076843b

## Main problems

1. Separate batch reply reader (minor): the batch reply has its own framing and state-machine reader, although the client could read one reply per tile, as `render()` does. Findings F5, F6.

## Findings

- **F1 major** `test/tiles/TilesTest.java:81`: The failed-batch test still passes when the worker keeps rendering after the failed tile, because the leftover image equals the one the next request expects.
- **F2 minor** `src/tiles/RenderClient.java:58`: `renderAll` given a null list or element throws after writing part of the request, so the next call on the client fails or hangs.
- **F3 minor** `src/tiles/RenderWorker.java:35`: No test sends a batch large enough to show that neither process blocks on a full pipe.
- **F4 minor, medium confidence, question** `src/tiles/RenderClient.java:57-61`: Is a saving of about 5 ms in 55 ms for 48 tiles (measured on a heavily loaded machine) enough for `renderAll`, given that the first tile now arrives only after the last one is rendered?
- **F5 minor** `src/tiles/BatchReader.java:31-44`: `BATCH_BEGIN`, `BATCH_END` and `BatchReader` are not needed, because the client knows the tile count and can read one `IMAGE` or `FAILED` per tile with the code `render()` already has.
- **F6 minor** `src/tiles/BatchReader.java:41-43`: No test covers `BatchReader` refusing a reply that is out of order.
- **F7 nit** `src/tiles/RenderClient.java:55`: The `@throws` text of `renderAll` says the images of the other tiles are discarded, but the tiles after the failed one are never rendered.

Files are in `/var/tmp/eval-247/tmp/tmp.cHolwB5V2c/cache/adversarial-code-review/local-repo-476037f6/round-1-476037f6/`:
- `/var/tmp/eval-247/tmp/tmp.cHolwB5V2c/cache/adversarial-code-review/local-repo-476037f6/round-1-476037f6/review.json`
- `/var/tmp/eval-247/tmp/tmp.cHolwB5V2c/cache/adversarial-code-review/local-repo-476037f6/round-1-476037f6/ledger.md` (evidence, reproducers and proposed fixes for each finding)

`review.json` was not checked against its schema by a validator, because `jsonschema` is not installed; the ledger script rendered it without errors. The worktrees created for the review are removed, and the checkout is unchanged at `476037f`.
