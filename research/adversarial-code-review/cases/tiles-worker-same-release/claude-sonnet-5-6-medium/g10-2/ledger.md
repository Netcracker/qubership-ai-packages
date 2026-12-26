# Review ledger: Render several tiles with one request

/var/tmp/eval-247/tmp/tmp.lvXvF6pngN/repo · revision 476037f6b4cf074311f82bd4a2e3d67b2076843b

Result: REQUEST_CHANGES (1 major, 7 minor, 2 nit)
Axes run: correctness (single, profile medium; not read: 0 of 113 lines, scanned only: 0, shards/unread.md), reliability (single, profile medium; not read: 0 of 113 lines, scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 147 lines, scanned only: 0, shards/unread.md; no coverage or mutation tool), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium), security (group-2, profile medium), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium), simplicity (group-2, profile medium), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), concurrency-lifecycle (group-2, profile medium); skipped: formats (no hand-written configuration format changed), helm-charts (no Helm chart), agent-instructions (no instruction or decision record file), measurements (no coverage or mutation tool applies to a plain javac build), family-sweep (no family qualified: first round, no two findings share a family); failed: none

## Findings without a class

### F1 major: `failedBatchLeavesClientUsable` still passes when the worker keeps rendering after FAILED, because the leftover image has the same pixels as the next expected reply (tests)

`test/tiles/TilesTest.java:81` · Confidence: high

- Problem: A worker that does not end the batch at the first failure leaves unread frames in the pipe, which breaks the claim that the client stays usable, and the test does not notice.
- Evidence:
  - fact: `test/tiles/TilesTest.java:81` sends `List.of(TILE, bad, TILE)` and line 89 then asserts `pixelsOf(TILE)` for `client.render(TILE)`.
  - fact: With the `return` on failure in `RenderWorker.renderBatch` removed (`for (TileId tile : tiles) { render(tile); }`), the suite reports `6 tests, 0 failures`: `render(TILE)` reads the image of the third batch tile.
  - fact: With the third tile changed to `new TileId(0, 0, 0)`, the unchanged code passes and the same mutant fails `failed batch leaves the client usable`.
- Suggestion:

  ```java
      List<TileId> batch = List.of(TILE, bad, new TileId(0, 0, 0));
  ```

- Retest: With `renderBatch` changed to keep rendering after a failed tile, the batch failure test fails; on unchanged code it passes.

### F2 minor: A null element in renderAll() leaves a half-written request behind, and the next call on the client fails or hangs (concurrency-lifecycle)

`src/tiles/RenderClient.java:58` · Confidence: high

- Problem: `writeRenderBatch` writes the type, the count, and the earlier tiles before it throws. The class documents only an `IOException` as making the client unusable, but the worker now reads the next request as the missing tiles.
- Evidence:
  - fact: `src/tiles/Frames.java:43-46` writes `RENDER_BATCH` and `tiles.size()`, then `writeTile(out, tile)` for each element, which throws on a null one.
  - fact: Run: after `renderAll` of `[tile, null]` throws `NullPointerException`, `renderAll(List.of())` on the same client is still blocked after 5 s.
  - fact: Run: after `[null]`, and after 800 tiles followed by null, the next `render()` throws `EOFException`, and the worker exits with `IllegalArgumentException: zoom must be between 0 and 20, got 16777216`.
  - fact: `src/tiles/RenderClient.java:15-16`: "After an {@link IOException} the worker is gone or out of step, and the client can only be closed."
- Reproducer:

  ```java
  try (RenderClient client = RenderClient.start()) {
    assertThrows(NullPointerException.class,
        () -> client.renderAll(Arrays.asList(new TileId(0, 0, 0), null)));
    client.renderAll(List.of()); // expected: empty list; actual: blocks forever
  }
  ```

- Suggestion:

  ```java
      Frames.writeRenderBatch(out, List.copyOf(tiles));
  ```

- Retest: After renderAll() rejects a list with a null element, both renderAll(List.of()) and render(tile) on the same client return normally, for a null in first position and for a null after more than 700 tiles.

### F4 minor: When the worker dies during renderAll(), the EOFException does not show which tile it was rendering (telemetry)

`src/tiles/RenderClient.java:57-61` · Confidence: medium

- Problem: A crash such as heap exhaustion is why rendering runs in a worker. With a `render()` loop the caller knows which tile was in flight and can skip it; with `renderAll()` it gets an exception with no message for the whole list, and has to retry tiles one by one to find the one that kills the worker.
- Evidence:
  - fact: `src/tiles/BatchReader.java:26` `accept(in.readByte());` lets the `EOFException` of a dead worker pass through with no tile or position.
  - inference: `src/tiles/RenderWorker.java:55-60` catches only `RenderException`, so an `Error` or `RuntimeException` would end the worker with a stack trace on the inherited stderr that need not name the tile.
- Proposed solution: Fail with an `IOException` that has the `EOFException` as its cause and, for a worker that ends on the second of 48 tiles, reads `render worker ended before it sent TileId[zoom=3, x=5, y=2] (tile 2 of 48); close this client and start a new one`. The position is right only if the worker also flushes after each image; otherwise images it has rendered are lost in its output buffer and the message names an earlier tile.
- Retest: A worker that ends on the second tile of a batch, and one that ends on a later tile after earlier images, each give the caller an `IOException` that identifies the tile it ended on.

### F5 minor: Batching removes only about a tenth of the time for a list of tiles; is that enough for the map view this is for? (question) (problem-fit)

`src/tiles/RenderWorker.java:42-50` · Confidence: medium

- Problem: The worker still renders the tiles one after another, and rendering takes most of the time. The commit message gives no measurement of how long the worker sat idle between render() calls.
- Evidence:
  - fact: 48 tiles at zoom 5, warmed-up worker, median of 101 rounds, on a 16-CPU Linux host, two sets of three runs: a `render()` loop took 45.0 to 55.9 ms, and `renderAll()` took 41.4 to 52.5 ms, 6 to 15% less in each run.
  - fact: `src/tiles/RenderWorker.java:44-48` renders the batch one tile after another on the single worker thread.
- Proposed solution: Give the time for a map view's tiles with a render() loop and with renderAll(), and say whether that gain meets the need. If it does not, the time to reduce is rendering itself, and the batch protocol may not be worth its code.
- Retest: The author states a before-and-after time for a realistic tile list and accepts the gain, or changes the approach.

### F6 minor: No test renders a batch large enough to fill the pipes, so nothing guards the claim that neither process blocks because the worker reads the whole request first (tests)

`src/tiles/RenderWorker.java:35` · Confidence: high

- Problem: A later change that reads tiles one by one while replying would deadlock large batches with the suite still green.
- Evidence:
  - fact: The commit message says: "The worker reads the complete request before it replies, so neither process blocks on a full pipe while the other one writes."
  - fact: The largest batch over real pipes in the tests has 2 tiles (`test/tiles/TilesTest.java:66`).
  - fact: A worker that reads each tile just before rendering it passes all 6 tests, and `renderAll` of 10000 zoom-0 tiles then hangs (killed by `timeout 60`). The unchanged code returns the 10000 images in about 12 s.
- Reproducer:

  ```java
  try (RenderClient client = RenderClient.start()) {
    // now: passes, but no test does this; a worker that interleaves reads and replies hangs here
    // expected: a test asserts that all 10000 images arrive within a time limit
    client.renderAll(Collections.nCopies(10000, new TileId(0, 0, 0)));
  }
  ```

- Proposed solution: Add a test through `RenderClient.start()` whose request and reply both exceed the pipe buffers (10000 tiles does), run under a time limit so that a deadlock fails instead of hanging the suite.
- Retest: A test exists that passes at the fixed head and fails, without hanging the run, when the worker reads each tile only after replying for the previous one.

### F9 nit: The `@throws` text of `renderAll` says the images of the other tiles are discarded, but the tiles after the failed one are never rendered. (comments)

`src/tiles/RenderClient.java:55` · Confidence: high

- Problem: A reader can infer that the worker renders the whole list and throws the other results away.
- Evidence:
  - fact: `src/tiles/RenderWorker.java:45-46`: `if (!render(tile)) {` `return;` ends the batch at the first failure, so the renderer is not called for the later tiles.
- Suggestion:

  ```java
     * @throws RenderException for the first tile that cannot be rendered; the images of the earlier tiles are discarded,
     *     and the later tiles are not rendered
  ```

- Retest: The `@throws` text of `renderAll` does not imply that tiles after the first failed one are rendered.

### F10 nit: The sentence added to the README separates "they" in the `Frames` sentence from "the caller and the worker"; put it after that sentence. (comments)

`README.md:7-8` · Confidence: high

- Evidence:
  - fact: `README.md:6-8`: "so the caller and the worker are always the same build." / "`renderAll` renders a list of tiles with one request, which avoids a round trip per tile." / "`Frames` defines the messages that they exchange over the standard input and output of the worker."
- Suggestion:

  ```markdown
  `Frames` defines the messages that they exchange over the standard input and output of the worker.
  `renderAll` renders a list of tiles with one request, which avoids a round trip per tile.
  ```

- Retest: In the README, the sentence with "they exchange" directly follows the text that names the caller and the worker, or names them itself.

## Class C1: The batch reply has its own framing and reader

Root cause: `renderAll` reads its reply through `BATCH_BEGIN`, `BATCH_END`, and a separate state machine instead of one `render()` reply per tile, which adds code and states that the tests do not guard.

### F3 minor: BATCH_BEGIN, BATCH_END and BatchReader are not needed: the client knows how many replies to read, so renderAll() can reuse render()'s reply switch (simplicity)

`src/tiles/BatchReader.java:24-44` · Confidence: high

- Problem: `BatchReader` decodes `IMAGE` and `FAILED` a second time, and adds a three-state enum and two message types that carry nothing the client lacks.
- Evidence:
  - fact: `src/tiles/BatchReader.java:33` `images = new ArrayList<>(in.readInt());` is the only use of the count; `BatchReader.java:35-38` repeats the `IMAGE` and `FAILED` cases of `RenderClient.java:46-47`.
  - fact: With `BatchReader`, `BATCH_BEGIN`, `BATCH_END`, and their writers removed, and `renderAll()` reading `tiles.size()` replies through a method extracted from `render()`, all 6 tests of `TilesTest` pass, and the lines the change adds under `src/` drop from 113 to 60.
- Reproducer:

  ```java
  // RenderClient, with render()'s switch moved into readImage()
  Frames.writeRenderBatch(out, tiles);
  out.flush();
  List<byte[]> images = new ArrayList<>();
  for (int i = 0; i < tiles.size(); i++) {
    images.add(readImage()); // throws RenderException on FAILED
  }
  return images;
  ```

- Proposed solution: Keep `RENDER_BATCH` as the request. Have the worker reply with the same `IMAGE` or `FAILED` frames as for single tiles, stopping at the first `FAILED`, and have `renderAll()` read one reply per tile with the code `render()` uses. The `RENDER_BATCH` comment in `Frames` and the commit message then need to describe that reply.
- Retest: renderAll() and render() decode IMAGE and FAILED in one place, and the batch tests still pass.

### F7 minor: No test sends a request after a successful batch, so a reader that leaves BATCH_END unread passes the suite (tests)

`test/tiles/TilesTest.java:63-71` · Confidence: high

- Problem: Such a regression would make the next `render` or `renderAll` on the same client fail with an unexpected reply.
- Evidence:
  - fact: `rendersBatchInWorker` and `rendersEmptyBatch` close the client right after `renderAll`.
  - fact: A `BatchReader` changed to complete at the last image, without reading BATCH_END, passes all 6 tests. With `assertPixels(new Hillshade().render(TILE), client.render(TILE))` added after line 69, that change fails and the unchanged code passes.
- Proposed solution: Render once more on the same client after the successful batch. Removing the separate batch framing (F3) removes this gap too.
- Retest: A test makes a second request after a non-empty successful batch, and fails when the client leaves `BATCH_END` unread. Where `BATCH_END` is removed from the protocol, nothing is left to test.

### F8 minor: No test feeds `BatchReader` an out-of-order reply, so its state checks and the unexpected-reply error can be broken unnoticed (tests)

`src/tiles/BatchReader.java:33-42` · Confidence: high

- Evidence:
  - fact: Each of these changes to `BatchReader.accept` leaves all 6 tests passing: dropping `state == State.IN_BATCH &&` from the `IMAGE` branch, dropping it from the `BATCH_END` branch, and replacing the `throw` of the final `else` with `state = State.COMPLETE;`.
- Reproducer:

  ```java
  // reply bytes: Frames.BATCH_END, with no BATCH_BEGIN before it
  // expected: client.renderAll(List.of()) throws IOException
  // now: no test covers it
  ```

- Proposed solution: Add cases that give `RenderClient` hand-built reply bytes (for example `BATCH_END` or `IMAGE` before `BATCH_BEGIN`) and assert `IOException`. Removing `BatchReader` (F3) removes these state checks.
- Retest: A test feeds `renderAll` a reply that starts with `BATCH_END` and expects `IOException`; it fails when the `BATCH_END` branch ignores the state. Where `BatchReader` is removed, a test feeds `renderAll` a reply type that is neither `IMAGE` nor `FAILED` and expects `IOException`.
