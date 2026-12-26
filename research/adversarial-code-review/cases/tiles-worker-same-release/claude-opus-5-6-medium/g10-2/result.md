# Review: Render several tiles with one request

Result: REQUEST_CHANGES (2 major, 4 minor, 1 nit)
Revision: 906d4ec215fdf4134e10185fa10cfda4636b2270...476037f6b4cf074311f82bd4a2e3d67b2076843b

The review found no wrong behavior in `renderAll()`. All 6 tests pass, and batches of up to 50,000 tiles finished without a deadlock. After a failed batch, the client could still render. Both `major` findings are about tests that pass on a broken implementation.

## Findings

- **F1 major** `test/tiles/TilesTest.java:81`: The failed-batch test passes even when the worker keeps rendering after the failure and leaves stale replies in the pipe. The ledger has a one-line fix.
- **F2 major** `test/tiles/TilesTest.java:63`: No test sends a request after a successful batch, so a client that leaves the end of the reply in the pipe passes.
- **F3 minor** `src/tiles/RenderWorker.java:35`: No test checks that the worker reads the whole batch request before it replies. The commit message gives this order as the reason that neither process blocks on a full pipe.
- **F4 minor** `src/tiles/BatchReader.java:41`: No test checks that `renderAll()` fails on a reply with an unexpected message.
- **F5 minor** `src/tiles/BatchReader.java:24`: `BatchReader`, `BATCH_BEGIN`, and `BATCH_END` can go: the client knows how many tiles it requested and can read that many replies in a loop.
- **F6 minor, medium confidence, question** `src/tiles/RenderClient.java:57`: How much time does `renderAll()` save over calling `render()` in a loop? The commit message justifies the change by speed and gives no number. Three runs of 48 tiles on a heavily loaded machine showed a median saving of 2% to 15%.
- **F7 nit** `README.md:7`: The sentence about `renderAll` separates "they exchange" from the caller and the worker it refers to.

Decide on F5 before writing the tests: the cases for F2, F3, and F4 are worded to hold with or without the markers.

The evidence, proposed fixes, and test code are in the ledger. Nothing was published. The review's clone and worktrees are removed, and your checkout is unchanged.

- Ledger: `/var/tmp/eval-247/tmp/tmp.IEw1YiView/cache/adversarial-code-review/local-repo-476037f6/round-1-476037f6/ledger.md`
- Review data: `/var/tmp/eval-247/tmp/tmp.IEw1YiView/cache/adversarial-code-review/local-repo-476037f6/round-1-476037f6/review.json`
