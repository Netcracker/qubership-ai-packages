# Review ledger: Render several tiles with one request

906d4ec215fdf4134e10185fa10cfda4636b2270..476037f6b4cf074311f82bd4a2e3d67b2076843b · revision 476037f6b4cf074311f82bd4a2e3d67b2076843b

Result: REQUEST_CHANGES (4 major, 3 minor, 0 nit)
Axes run: correctness (single, profile medium; not read: 0 of 113 lines (0%), scanned only: 0, shards/unread.md), simplicity (single, profile medium; not read: 0 of 113 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 147 lines (0%), scanned only: 0, shards/unread.md; no coverage or mutation tool ran, so no report names changed lines that no test checks), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 113 lines (0%), scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 113 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 113 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), concurrency-lifecycle (group-2, profile medium; not read: 0 of 113 lines (0%), scanned only: 0, shards/unread.md); skipped: measurements (the repository has no Gradle or Maven build and names no coverage or mutation tool), result-fidelity (the change transports pixels and computes no value itself), security (no trust boundary: both ends of the pipe are the same build, and no dependency or secret changes), formats (no format that a person writes by hand), helm-charts (no Helm chart), agent-instructions (no instruction or decision-record file changed), family-sweep (no family qualified); failed: none

## Class C1: The batch reply carries frames that the client does not need

Root cause: The reply to a batch has begin and end frames that repeat what the client knows from its own request, so it needs a state machine, and that needs tests of its own.

### F1 major: The client already knows how many images to expect, so `BatchReader`, `BATCH_BEGIN`, and `BATCH_END` can be replaced by a loop over the single-tile reply (simplicity)

`src/tiles/BatchReader.java:24-44` · Confidence: high

- Problem: The begin and end frames tell the client nothing that it does not know from the list it sent and the first `FAILED`. They cost a class with three states, two message types, two write methods, and a second copy of the `IMAGE`/`FAILED` decoding in `render()`, all of which later protocol changes must keep in step.
- Evidence:
  - fact: The reply has exactly one `IMAGE` per requested tile, or stops at the first `FAILED` (`src/tiles/RenderWorker.java:42-50`), and `renderAll` holds `tiles` when it reads the reply (`src/tiles/RenderClient.java:57-61`).
  - fact: The count in `BATCH_BEGIN` only sets a list capacity: `images = new ArrayList<>(in.readInt());` (`src/tiles/BatchReader.java:33`). It is never compared with the images received or the tiles requested.
  - fact: `src/tiles/BatchReader.java:35-38` decodes `IMAGE` and `FAILED` the same way as `src/tiles/RenderClient.java:45-47`.
  - fact: With the proposed change applied to the reviewed head, all 6 tests pass, including the empty batch and the failed batch followed by `render()` (`javac -d "$out" $(find src test -name '*.java') && java -cp "$out" tiles.TilesTest`). It deletes 65 of the 113 lines the change adds under `src` and adds 12.
  - fact: The commit message describes the state machine and gives no reason for the begin and end frames. Its reason for one request, that neither process blocks on a full pipe, still holds: `RENDER_BATCH` and `readTiles` stay, so the worker still reads the whole request before it replies.
  - inference: `Frames` says that both processes run the same build and that the format may change in any commit (`src/tiles/Frames.java:10-11`), so no other reader would need the envelope.
- Proposed solution: Keep `RENDER_BATCH`. Move the reply `switch` of `render()` into a private `readImage()`, and have `renderAll` call it once per requested tile:
  
  ```java
  List<byte[]> images = new ArrayList<>(tiles.size());
  for (int i = 0; i < tiles.size(); i++) {
    images.add(readImage());
  }
  return images;
  ```
  
  A `FAILED` still throws the same `RenderException` with nothing left unread, and an unexpected type still throws `IOException`. The worker still has to read the whole request before it replies. Then delete `BatchReader`, `BATCH_BEGIN`, `BATCH_END`, and their write methods, drop the two calls in `renderBatch`, and update the comment of `RENDER_BATCH`.
- Retest: The reply to a batch carries no frame whose content the client already knows, and `IMAGE` and `FAILED` are decoded in one place. A batch of two tiles returns both images in request order, an empty batch returns an empty list, and a batch whose second of three tiles fails throws the `RenderException` of that tile, after which `render()` on the same client returns the right pixels. Alternatively, the author names a case that needs the begin or end frame.
- Introduced by: 476037f6b4cf074311f82bd4a2e3d67b2076843b

### F7 minor: No test feeds `BatchReader` a reply that is out of order, so its check for unexpected replies can be removed unnoticed (tests)

`src/tiles/BatchReader.java:31-43` · Confidence: high

- Problem: The states exist to reject such replies with an IOException, which tells the caller that the client can only be closed.
- Evidence:
  - fact: With the `state == State.IN_BATCH &&` conditions removed and the `throw new IOException("unexpected reply " ...)` replaced by a comment, TilesTest prints "6 tests, 0 failures".
  - fact: At the reviewed head the replies `{6}`, `{5,0,0,0,1,5,0,0,0,1}`, and `{5,0,0,0,1,9}` each give an IOException, such as "unexpected reply 6 in state BEFORE_BATCH".
- Reproducer:

  ```java
  // Current: no such test. Expected: each reply is refused with an IOException.
  RenderClient client =
      new RenderClient(new ByteArrayInputStream(new byte[] {Frames.BATCH_END}), new ByteArrayOutputStream());
  assertThrows(IOException.class, () -> client.renderAll(List.of(TILE)));
  ```

- Proposed solution: F1 removes the states that this check guards, and with them the need for these cases. If F1 is deferred, this finding is deferred with it.
- Retest: Either the reply to a batch has no begin and end frames, so that no order of frames is left to check, or tests for `BATCH_END` before `BATCH_BEGIN` and for a second `BATCH_BEGIN` inside a batch each expect an `IOException` and fail when `BatchReader` ignores unexpected replies.
- Introduced by: 476037f6b4cf074311f82bd4a2e3d67b2076843b

## Class C2: The rule that the worker reads the whole request first is recorded only in the commit message

Root cause: The batch cannot deadlock only because the worker reads the complete request before it replies, and neither a comment nor a test in the repository holds that rule.

### F4 major: No test covers the claim that the worker reads the complete request before it replies (tests)

`src/tiles/RenderWorker.java:35` · Confidence: high

- Problem: The commit message gives this as the reason that neither process blocks on a full pipe. A worker that reads each tile just before it renders it passes every test and hangs on a large batch.
- Evidence:
  - fact: The commit message says: "The worker reads the complete request before it replies, so neither process blocks on a full pipe while the other one writes."
  - fact: With `renderBatch` changed to call `Frames.readTile(in)` inside its loop, and to read the remaining tiles after a failure, TilesTest prints "6 tests, 0 failures".
  - fact: With the same change, `renderAll` of 20000 tiles against the real worker process had not returned after 60 s. The unmodified code returned in 16 s and 23 s in two runs.
  - fact: The largest batch in the tests has three tiles (test/tiles/TilesTest.java:81), and its request fits in one 8192-byte read of the worker's buffer.
  - fact: The test in the reproducer passes at the reviewed head and fails with the changed worker: "expected 0, got 43621".
- Reproducer:

  ```java
  private static void readsWholeBatchBeforeReplying() throws Exception {
    ByteArrayOutputStream requests = new ByteArrayOutputStream();
    Frames.writeRenderBatch(new DataOutputStream(requests), Collections.nCopies(5000, TILE));
    ByteArrayInputStream in = new ByteArrayInputStream(requests.toByteArray());
    List<Integer> unread = new ArrayList<>();
    OutputStream out = new OutputStream() {
      @Override
      public void write(int b) {
        unread.add(in.available());
      }
    };
    new RenderWorker(TilesTest::pixelsOf, in, out).run();
    // Current: no such test. Expected: 0 bytes of the request are unread at the first reply byte.
    assertEquals(0, unread.get(0));
  }
  ```

- Proposed solution: Add the test in the reproducer. Its request is larger than the worker's input buffer, so it needs no process and no timeout.
- Retest: A test exists that passes on the unmodified worker and fails when renderBatch reads each tile of the request just before it renders it.
- Introduced by: 476037f6b4cf074311f82bd4a2e3d67b2076843b

### F5 minor: No comment says that the worker must read the whole batch request before it replies, and a worker that renders while it reads deadlocks (comments)

`src/tiles/Frames.java:26-27` · Confidence: high

- Problem: Only the commit message records the rule. `Frames.readTiles` looks like a needless intermediate list, so a maintainer could render each tile as it is read. Small batches would still work, and a large one would hang both processes once both pipes are full.
- Evidence:
  - fact: Commit message: "The worker reads the complete request before it replies, so neither process blocks on a full pipe while the other one writes." No comment in `src/tiles` states this.
  - fact: `RenderClient.renderAll` writes the whole request before it reads any reply (`src/tiles/RenderClient.java:58-60`).
  - fact: With `RenderWorker.renderBatch` changed to call `Frames.readTile` inside its loop, `renderAll` returned for 1000 tiles and had not returned after 60 seconds for 20000. The reviewed code returns for 20000.
- Reproducer:

  ```java
  // RenderWorker.renderBatch, rendering each tile as it is read
  int count = in.readInt();
  Frames.writeBatchBegin(out, count);
  for (int i = 0; i < count; i++) {
    if (!render(Frames.readTile(in))) {
      return;
    }
  }
  Frames.writeBatchEnd(out);
  // current with this edit: renderAll of 1000 tiles returns, renderAll of 20000 tiles hangs
  // expected: a comment warns against the edit
  ```

- Suggestion:

  ```java
     *
     * <p>The worker must read the whole request before it replies. The client reads no reply until it has written the
     * request, so both processes could otherwise block on full pipes.
     */
    static final byte RENDER_BATCH = 4;
  ```

- Retest: A comment on the batch message or on the code that reads it states that the worker reads the whole request before it writes a reply, and why; or the client reads replies while it writes, and `renderAll` of 20000 tiles returns with a worker that renders while it reads.
- Introduced by: 476037f6b4cf074311f82bd4a2e3d67b2076843b

## Findings without a class

### F2 major: `renderAll()` shortens a 48-tile view by only 6% to 12%, because rendering the tiles one after another, not waiting between requests, takes the time (problem-fit, change-description, tests)

`src/tiles/RenderWorker.java:42-50` · Confidence: medium

- Problem: The idle worker between tiles is the reason the commit message gives for the change. That idle time is about 0.1 ms per tile, against about 1 ms to render it, so the user of a map view waits almost as long as with a `render()` loop.
- Evidence:
  - fact: The commit message says: "A map view needs dozens of tiles, and render() waits for each one before it sends the next request, so the worker sits idle between tiles." It gives no measurement.
  - fact: Medians for 48 tiles with `Hillshade`, in nine runs of three separate benchmarks after warm-up, on a 16-core machine with JDK 25 that was under other load: a `render()` loop took 46.8 to 58.8 ms, `renderAll()` 43.2 to 53.1 ms, and `Hillshade.render()` in the calling process, without a worker, 44.7 to 51.9 ms. Within each run, `renderAll()` was 6% to 12% faster than the loop.
  - fact: Five shorter runs on the same loaded machine, three rounds each without a separate warm-up, showed no consistent gain: 52 to 121 ms for the loop and 52 to 78 ms for `renderAll()` with 48 tiles.
  - fact: `renderBatch` renders in a sequential loop: `for (TileId tile : tiles) {` / `if (!render(tile)) {` (`src/tiles/RenderWorker.java:44-45`).
  - fact: With that loop changed to render on a parallel stream and to send the results in request order, `renderAll()` of the same 48 tiles took 9.3, 21.2, and 12.4 ms, and all 6 tests passed.
  - inference: `renderAll()` already takes about as long as rendering without a worker, so no change to the messages alone can shorten it much further.
- Reproducer:

  ```java
  // tiles: 48 different TileIds at zoom 6; repeat until the times settle, then take the median
  for (TileId tile : tiles) client.render(tile);           // current: 47 to 59 ms
  client.renderAll(tiles);                                 // current: 43 to 53 ms
  for (TileId tile : tiles) new Hillshade().render(tile);  // 45 to 52 ms, no worker at all
  ```

- Proposed solution: Decide whether the round trip or the rendering is to be shortened.
  
  - To shorten the view, render the tiles of a batch in parallel in the worker, and still send the images in request order and report the first failure in request order. `Renderer` then has to state that `render` may be called by several threads at once, which its contract does not say today; `Hillshade` keeps no state and already allows it.
  - If a saving of about 0.1 ms per tile is what the caller needs, state the measured saving in the commit message, with the number of tiles and the machine, so that a reviewer can weigh it against the new messages.
- Retest: Either `renderAll()` of 48 tiles takes clearly less time on a multi-core machine than 48 calls of `Hillshade.render()` in one thread, and still returns the images in request order; or the commit message gives the measured saving against a `render()` loop with the number of tiles, and claims no more than that.
- Introduced by: 476037f6b4cf074311f82bd4a2e3d67b2076843b

### F3 major: The failed-batch test passes even when the worker keeps sending images after FAILED, because the leftover image and the next requested tile are both TILE (tests)

`test/tiles/TilesTest.java:81` · Confidence: high

- Problem: If the worker does not stop at the failed tile, the client is out of step: its next render() returns an image left over from the batch. This test is the only check of the claim that the client stays usable, and it cannot see that defect.
- Evidence:
  - fact: With `if (!render(tile)) { return; }` in `RenderWorker.renderBatch` (src/tiles/RenderWorker.java:45-47) replaced by `render(tile);`, `java -cp "$out" tiles.TilesTest` prints "ok   failed batch leaves the client usable" and "6 tests, 0 failures".
  - fact: test/tiles/TilesTest.java:81 ends the batch with `TILE`, and line 89 reads `assertPixels(pixelsOf(TILE), client.render(TILE));`, so the leftover image has the expected pixels.
  - fact: With the suggested line, the unmodified worker passes and the changed worker fails with "expected [3, 5, 2], got [0, 0, 0]".
- Suggestion:

  ```java
      List<TileId> batch = List.of(TILE, bad, new TileId(0, 0, 0));
  ```

- Retest: The failed-batch test fails when RenderWorker.renderBatch continues with the remaining tiles after a failure, and passes on the unmodified worker.
- Introduced by: 476037f6b4cf074311f82bd4a2e3d67b2076843b

### F6 minor: When the worker dies during a batch, `renderAll()` throws an `EOFException` with no message, so the caller cannot tell how far the batch got or which tiles to suspect (telemetry)

`src/tiles/BatchReader.java:24-29` · Confidence: high

- Problem: With `render()` the caller knows the tile, because it asked for one. A caller that starts a new worker and sends the same batch again meets the same crash, and nothing in the exception narrows down which tile to leave out.
- Evidence:
  - fact: Neither `accept(in.readByte());` (`src/tiles/BatchReader.java:26`) nor `images.add(Frames.readPixels(in));` (`src/tiles/BatchReader.java:36`) adds anything to the exception when the worker's output ends.
  - fact: With a worker process whose renderer throws `OutOfMemoryError` for the fourth of five tiles, `renderAll` ended with `java.io.EOFException` and a null message, thrown from `Frames.readPixels`. Two complete images had arrived.
  - fact: README.md:3-4 names the crash as the case the worker process exists for: "Rendering runs in a worker process, so a crash there leaves the caller alive."
  - inference: The number of images received is a lower bound: the worker flushes only when its buffer fills or the batch ends, so finished images can be lost with the process. Here the third image was rendered and lost.
- Reproducer:

  ```java
  // The renderer in the worker process throws OutOfMemoryError for the tile bad.
  client.renderAll(List.of(ok, ok, ok, bad, ok));
  // current:  java.io.EOFException, getMessage() == null
  // expected: an IOException that says how many of the 5 images arrived
  ```

- Proposed solution: Where the client reads the reply to a batch, catch the end of input, also inside an image, and throw an `IOException` that has the original as its cause and says how many images arrived. For the reproducer:
  
  ```
  render worker exited after 2 of 5 images arrived; the cause may be tile 3 of the batch or a later one. Start a new RenderClient.
  ```
  
  To name the tile exactly, the worker would have to flush each image before it renders the next tile.
- Retest: A batch whose worker output ends after some complete images fails with an `IOException` whose message gives the batch size and the number of complete images received. The same holds when the output ends before the first image and in the middle of an image.
- Introduced by: 476037f6b4cf074311f82bd4a2e3d67b2076843b

## Needed to complete the review

- The commit names no linked issue and no real map-view workload, so the speed gain could be measured only on one loaded machine; a representative measurement can change the findings about the benefit.
