# Review: Render several tiles with one request

Result: REQUEST_CHANGES (1 major, 7 minor, 2 nit)
Revision: `906d4ec215fdf4134e10185fa10cfda4636b2270...476037f6b4cf074311f82bd4a2e3d67b2076843b`

The one major finding is a gap in a test, not a bug in the shipped code. The test meant to show that the client stays usable after a failed batch would still pass if it didn't.

## Main problems

1. **The batch reply has its own framing and reader** (minor): `renderAll` reads its reply through `BATCH_BEGIN`, `BATCH_END` and a separate state machine, instead of one `render()`-style reply per tile. That adds code and states that the tests don't guard. Findings F3, F7, F8.

## Findings

- **F1 major** `test/tiles/TilesTest.java:81`: `failedBatchLeavesClientUsable` still passes when the worker keeps rendering after `FAILED`, because the leftover image has the same pixels as the next expected reply. Making the third tile `new TileId(0, 0, 0)` catches it.
- **F2 minor** `src/tiles/RenderClient.java:58`: a null element in `renderAll()` leaves a half-written request, and the next call on the client fails or hangs. Passing `List.copyOf(tiles)` to `writeRenderBatch` rejects it before anything is written.
- **F3 minor** `src/tiles/BatchReader.java:24-44`: `BATCH_BEGIN`, `BATCH_END` and `BatchReader` aren't needed. The client knows how many replies to read, so `renderAll()` can reuse `render()`'s reply handling.
- **F4 minor, medium confidence** `src/tiles/RenderClient.java:57-61`: if the worker dies during `renderAll()`, the `EOFException` doesn't say which tile it was rendering.
- **F5 minor, medium confidence, question** `src/tiles/RenderWorker.java:42-50`: batching saved only 6–15% for 48 tiles in local timing, since rendering is still sequential. Is that enough for the map view?
- **F6 minor** `src/tiles/RenderWorker.java:35`: no test renders a batch large enough to fill the pipes, so nothing guards the no-deadlock claim.
- **F7 minor** `test/tiles/TilesTest.java:63-71`: no test sends a request after a successful batch, so a reader that leaves `BATCH_END` unread passes the suite.
- **F8 minor** `src/tiles/BatchReader.java:33-42`: no test sends `BatchReader` an out-of-order reply, so its state checks can break unnoticed.
- **F9 nit** `src/tiles/RenderClient.java:55`: the `@throws` text says the other tiles' images are discarded, but the tiles after the failed one are never rendered.
- **F10 nit** `README.md:7-8`: the added sentence separates "they" in the next sentence from "the caller and the worker".

No coverage or mutation tool applies to this plain `javac` build. Reviewers tried deliberate code breakages by hand to find the test gaps. The 6 existing tests pass at the head, and large batches completed without deadlock.

The details, evidence and suggested fixes are in the ledger. Nothing was published, the checkout is unchanged, and the review's temporary worktrees are removed.

Files are in `/var/tmp/eval-247/tmp/tmp.lvXvF6pngN/cache/adversarial-code-review/local-repo-476037f6/round-1-476037f6/`:
- `/var/tmp/eval-247/tmp/tmp.lvXvF6pngN/cache/adversarial-code-review/local-repo-476037f6/round-1-476037f6/review.json`
- `/var/tmp/eval-247/tmp/tmp.lvXvF6pngN/cache/adversarial-code-review/local-repo-476037f6/round-1-476037f6/ledger.md`
