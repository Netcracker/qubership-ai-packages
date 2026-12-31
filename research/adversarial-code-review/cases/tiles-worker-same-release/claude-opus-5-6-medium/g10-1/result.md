# Review: Render several tiles with one request

Result: REQUEST_CHANGES (4 major, 3 minor, 0 nit)
Revision: `906d4ec215fdf4134e10185fa10cfda4636b2270...476037f6b4cf074311f82bd4a2e3d67b2076843b`

The review found no wrong results in the code. All 6 tests pass, and a 20,000-tile batch against a real worker returned every image in request order. The major findings are about needless protocol, a small speed gain, and two test gaps.

## Main problems

1. **The batch reply carries frames that the client does not need (major):** the begin and end frames repeat what the client knows from its own request. They require a state machine, which then needs tests of its own. Findings F1, F7.
2. **The rule that the worker reads the whole request first is recorded only in the commit message (major):** the batch avoids a deadlock only because of this rule, and no comment or test in the repository holds it. Findings F4, F5.

## Findings

- **F1 major** `src/tiles/BatchReader.java:24-44`: The client already knows how many images to expect, so `BatchReader`, `BATCH_BEGIN`, and `BATCH_END` can be replaced by a loop over the single-tile reply.
- **F2 major, medium confidence** `src/tiles/RenderWorker.java:42-50`: `renderAll()` shortens a 48-tile view by only 6% to 12%, because rendering the tiles one after another, not waiting between requests, takes the time.
- **F3 major** `test/tiles/TilesTest.java:81`: The failed-batch test passes even when the worker keeps sending images after `FAILED`, because the leftover image and the next requested tile are both `TILE`.
- **F4 major** `src/tiles/RenderWorker.java:35`: No test covers the claim that the worker reads the complete request before it replies.
- **F5 minor** `src/tiles/Frames.java:26-27`: No comment says that the worker must read the whole batch request before it replies, and a worker that renders while it reads deadlocks.
- **F6 minor** `src/tiles/BatchReader.java:24-29`: When the worker dies during a batch, `renderAll()` throws an `EOFException` with no message, so the caller cannot tell how far the batch got or which tiles to suspect.
- **F7 minor** `src/tiles/BatchReader.java:31-43`: No test feeds `BatchReader` a reply that is out of order, so its check for unexpected replies can be removed unnoticed.

## Needed to complete the review

- What does a real map-view workload gain from `renderAll()`? The commit links no issue or workload, and the speed was measured only on one loaded machine. A representative measurement could change F2.

The ledger has the evidence, proposed fixes, and acceptance checks for each finding. Nothing was published, and the checkout is unchanged.

- `/var/tmp/eval-247/tmp/tmp.TDwsQAo9CS/cache/adversarial-code-review/local-repo-476037f6/round-1-476037f6/review.json`
- `/var/tmp/eval-247/tmp/tmp.TDwsQAo9CS/cache/adversarial-code-review/local-repo-476037f6/round-1-476037f6/ledger.md`
