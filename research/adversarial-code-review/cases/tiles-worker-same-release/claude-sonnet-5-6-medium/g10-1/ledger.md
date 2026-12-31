# Review ledger: Render several tiles with one request

/var/tmp/eval-247/tmp/tmp.cHolwB5V2c/repo · revision 476037f6b4cf074311f82bd4a2e3d67b2076843b

Result: REQUEST_CHANGES (1 major, 5 minor, 1 nit)
Axes run: correctness (single, profile medium, not read: 0 of 113 lines (0%), scanned only: 0, shards/unread.md), reliability (single, profile medium, not read: 0 of 113 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium, not read: 0 of 147 lines (0%), scanned only: 0, shards/unread.md; no coverage or mutation tool ran, so nothing names the changed lines no test checks), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium, not read: 0 of 113 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium, not read: 0 of 113 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium, not read: 0 of 113 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium, not read: 0 of 113 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), concurrency-lifecycle (group-2, profile medium, not read: 0 of 113 lines (0%), scanned only: 0, shards/unread.md); skipped: formats (no format a person writes by hand changed), helm-charts (no Helm chart), agent-instructions (no instruction file or decision record changed), measurements (no coverage or mutation tool: plain javac build), family-sweep (no defect family qualified); failed: none

## Findings without a class

### F1 major: The failed-batch test still passes when the worker keeps rendering after the failed tile, because the leftover image equals the one the next request expects (tests)

`test/tiles/TilesTest.java:81` · Confidence: high

- Problem: The test therefore cannot detect the out-of-step client that the commit message rules out.
- Evidence:
  - fact: `test/tiles/TilesTest.java:81` `List<TileId> batch = List.of(TILE, bad, TILE);` and `:89` `assertPixels(pixelsOf(TILE), client.render(TILE));`
  - fact: With the early return in `RenderWorker.renderBatch` replaced by a plain `render(tile);`, `tiles.TilesTest` gives 6 tests, 0 failures. With the third tile also changed to `new TileId(0, 0, 0)`, that worker fails with `expected [3, 5, 2], got [0, 0, 0]`, and the unmodified worker passes.
- Reproducer:

  ```java
  // RenderWorker.renderBatch without the early return
  for (TileId tile : tiles) {
    render(tile);
  }
  Frames.writeBatchEnd(out);
  // current: failedBatchLeavesClientUsable passes; expected: it fails
  ```

- Suggestion:

  ```java
      List<TileId> batch = List.of(TILE, bad, new TileId(0, 0, 0));
  ```

- Retest: With `RenderWorker.renderBatch` changed to keep rendering the remaining tiles after a `FAILED`, the failed-batch test fails; at the unmodified worker it passes.
- Introduced by: 476037f6b4cf074311f82bd4a2e3d67b2076843b

### F2 minor: `renderAll` given a null list or element throws after writing part of the request, so the next call on the client fails or hangs (correctness,reliability,concurrency-lifecycle)

`src/tiles/RenderClient.java:58` · Confidence: high

- Problem: The caller gets a `NullPointerException`, not an `IOException`, so by the class contract the client is still usable. The worker reads the next request as the rest of the unfinished batch: with a null element it exits and the call gets `EOFException`; with a null list both processes wait for each other.
- Evidence:
  - fact: `src/tiles/Frames.java:43-47` writes the type byte, then `tiles.size()`, then each element, so a null is dereferenced after earlier bytes are buffered.
  - fact: `src/tiles/RenderClient.java:15-16`: "After an {@link IOException} the worker is gone or out of step, and the client can only be closed."
  - fact: Run with a real worker: with a null first, in the middle, or last, `renderAll` throws `NullPointerException`, the worker dies with `IllegalArgumentException: zoom must be between 0 and 20, got 16777216`, and the next `render` throws `EOFException`. After `renderAll(null)`, the next `render` had not returned after 30 s.
  - fact: With `List.copyOf(tiles)` passed to `writeRenderBatch`, all of these throw `NullPointerException` and the next `render` returns the tile's 4096 pixels.
  - fact: `render(null)`, which this change does not touch, also leaves a partial request and ends the worker.
- Reproducer:

  ```java
  TileId tile = new TileId(3, 5, 2);
  try (RenderClient client = RenderClient.start()) {
    client.renderAll(Arrays.asList(tile, null)); // throws NullPointerException; catch it
    client.render(tile); // expected: pixels; actual: EOFException, worker exited
  }
  // after client.renderAll(null), client.render(tile) does not return
  ```

- Suggestion:

  ```java
      Frames.writeRenderBatch(out, List.copyOf(tiles));
  ```

- Retest: After `renderAll` throws for a list with a null element (first, middle, or last), and for a null list, `render(tile)` on the same client returns the tile's pixels.
- Introduced by: 476037f6b4cf074311f82bd4a2e3d67b2076843b

### F3 minor: No test sends a batch large enough to show that neither process blocks on a full pipe (tests)

`src/tiles/RenderWorker.java:35` · Confidence: high

- Problem: A later change that streams the request would hang callers with large batches while the suite stays green.
- Evidence:
  - fact: Commit message: "The worker reads the complete request before it replies, so neither process blocks on a full pipe while the other one writes."
  - fact: `test/tiles/TilesTest.java:66` `client.renderAll(List.of(TILE, other))` is the largest batch sent to a worker process; the others are empty (`:75`) or run in memory through `clientFor` (`:86`).
  - fact: A `RenderWorker` changed to read one tile, render it and write its image before reading the next passes all 6 tests, and a `renderAll` of 8000 copies of tile 0/0/0 against it hangs (stopped by a time limit). At the head the same call returns 8000 images.
- Reproducer:

  ```java
  try (RenderClient client = RenderClient.start()) {
    // 8000 * 12 bytes of request, about 32 MB of reply
    assertEquals(8000, client.renderAll(Collections.nCopies(8000, new TileId(0, 0, 0))).size());
  }
  // head: returns; worker that replies while still reading: hangs; no such test exists
  ```

- Proposed solution: Add a test against a real worker process with a batch whose request and reply both exceed the pipe and stream buffers, under a time bound so that a deadlock fails the test instead of hanging the suite; `TilesTest` has no timeout of its own.
- Retest: A test fails within a bounded time when the worker writes images before it has read the whole request, and passes at the head's worker.
- Introduced by: 476037f6b4cf074311f82bd4a2e3d67b2076843b

### F4 minor: Is a saving of about 5 ms in 55 ms for 48 tiles enough for `renderAll`, given that the first tile now arrives only after the last one is rendered? (question) (problem-fit)

`src/tiles/RenderClient.java:57-61` · Confidence: medium

- Problem: Rendering, not the round trip, takes most of the time. A map view that can draw each tile as `render()` returns it gets nothing from `renderAll` until the whole list is done. The answer depends on how the map view draws and on timings from the target machine.
- Evidence:
  - fact: Commit message: "A map view needs dozens of tiles, and render() waits for each one before it sends the next request, so the worker sits idle between tiles." It gives no measurement.
  - fact: Medians of 101 rounds of 48 tiles at zoom 8 with a real worker, three runs: `render()` loop 52.8, 56.1, 52.3 ms; `renderAll` 47.6, 51.3, 46.6 ms; `Hillshade.render` in process 45.2, 49.8, 46.7 ms; first tile of the loop about 1.1 ms. The 16-core machine had a load average above 30, so an idle machine may give other numbers.
  - fact: `src/tiles/RenderWorker.java:44-48` renders the batch sequentially, and `BatchReader.read()` returns only after `BATCH_END` (`src/tiles/BatchReader.java:24-29`).
- To check:

  ```java
  for (TileId t : tiles) client.render(t); // about 52-56 ms, first tile after about 1 ms
  client.renderAll(tiles);                 // about 47-51 ms, first tile only when all are done
  ```

- Proposed solution: If the gain matters, state the measured total and first-tile times in the commit message. If it does not, aim at the rendering time instead, for example by rendering tiles in parallel and handing each to the caller as it arrives.
- Retest: An answer that says whether the map view waits for all tiles before drawing, and gives total and first-tile times on the target machine for the `render()` loop and `renderAll` that justify the trade.
- Introduced by: 476037f6b4cf074311f82bd4a2e3d67b2076843b

### F7 nit: The `@throws` text of `renderAll` says the images of the other tiles are discarded, but the tiles after the failed one are never rendered (comments)

`src/tiles/RenderClient.java:55` · Confidence: high

- Problem: A caller can read this as saying that every other tile was tried, so only the reported one is bad.
- Evidence:
  - fact: `src/tiles/RenderClient.java:55`: "for the first tile that cannot be rendered; the images of the other tiles are discarded".
  - fact: `src/tiles/RenderWorker.java:44-48`: `renderBatch` returns at the first `render(tile)` that returns false, so no later tile reaches the renderer.
- Suggestion:

  ```java
     * @throws RenderException for the first tile that cannot be rendered; no later tile is rendered and no image returned
  ```

- Retest: The `@throws` text of `renderAll` states that the call returns no images and does not imply that tiles after the first failing one were rendered.
- Introduced by: 476037f6b4cf074311f82bd4a2e3d67b2076843b

## Class C1: Separate batch reply reader

Root cause: The batch reply has its own framing and state-machine reader although the client could read one reply per tile as render() does.

### F5 minor: `BATCH_BEGIN`, `BATCH_END`, and `BatchReader` are not needed: the client knows the tile count and can read one `IMAGE` or `FAILED` per tile with the code `render()` already has (simplicity)

`src/tiles/BatchReader.java:31-44` · Confidence: high

- Problem: A second reply reader with a three-state enum and two more frame types have to be maintained, and they carry nothing the client lacks: it sent the list, and both processes are the same build.
- Evidence:
  - fact: `src/tiles/BatchReader.java:35-38` handles `IMAGE` and `FAILED` as the switch in `src/tiles/RenderClient.java:45-49` does.
  - fact: `src/tiles/BatchReader.java:33` uses the `BATCH_BEGIN` count only as a list capacity.
  - fact: With `BatchReader` and the two frame types deleted, and `render()`'s switch moved into a `readImage()` method that `renderAll` calls `tiles.size()` times, all 6 tests pass, including the empty and the failed batch.
- Reproducer:

  ```java
  Frames.writeRenderBatch(out, tiles);
  out.flush();
  List<byte[]> images = new ArrayList<>(tiles.size());
  for (int i = 0; i < tiles.size(); i++) {
    images.add(readImage()); // render()'s IMAGE/FAILED switch
  }
  return images;
  ```

- Proposed solution: Keep `RENDER_BATCH` as the request, let the worker reply with one `IMAGE` per tile and stop after a `FAILED`, and read the replies in `renderAll` through a method shared with `render()`. Drop `BatchReader`, `BATCH_BEGIN`, `BATCH_END`, and their writers, and update the Javadoc of `RENDER_BATCH` and the commit message to match.
- Retest: The batch reply has no frame or reader that duplicates `render()`'s handling and the batch tests (order, empty, failed then reused) pass; or the author states what the begin and end frames protect against.
- Introduced by: 476037f6b4cf074311f82bd4a2e3d67b2076843b

### F6 minor: No test covers `BatchReader` refusing a reply that is out of order (tests)

`src/tiles/BatchReader.java:41-43` · Confidence: high

- Problem: A change that makes the reader accept a wrong frame and return a partial or null list would go unnoticed.
- Evidence:
  - fact: With `throw new IOException("unexpected reply " + type + " in state " + state);` replaced by `state = State.COMPLETE;`, the suite gives 6 tests, 0 failures.
- Reproducer:

  ```java
  BatchReader reader = new BatchReader(
      new DataInputStream(new ByteArrayInputStream(new byte[] {Frames.BATCH_END})));
  assertThrows(IOException.class, reader::read);
  // head: would pass; no such test exists
  ```

- Proposed solution: F5 removes this branch together with `BatchReader`, and then no test is owed for it. If F5 is deferred, feed `BatchReader` hand-built bytes, one frame that is wrong before `BATCH_BEGIN` and one that is wrong inside a batch, each expecting `IOException`.
- Retest: Either `BatchReader`'s state check no longer exists, or tests fail when it stops throwing `IOException` for a frame its state does not allow, both before `BATCH_BEGIN` and after it.
- Introduced by: 476037f6b4cf074311f82bd4a2e3d67b2076843b
