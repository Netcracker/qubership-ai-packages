# Review ledger: Render several tiles with one request

/var/tmp/eval-247/tmp/tmp.IEw1YiView/repo · revision 476037f6b4cf074311f82bd4a2e3d67b2076843b

Result: REQUEST_CHANGES (2 major, 4 minor, 1 nit)
Axes run: correctness (single, profile medium; not read: 0 of 113 lines (0%), scanned only: 0, shards/unread.md), concurrency-lifecycle (single, profile medium; not read: 0 of 113 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 147 lines (0%), scanned only: 0, shards/unread.md; no coverage or mutation tool ran, so no report names changed lines that no test checks), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 113 lines (0%), scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 113 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium; not read: 0 of 113 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 113 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 113 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium); skipped: result-fidelity (the change transports pixels and does not compute or redefine a reported value), formats (no hand-written format changed), helm-charts (no Helm chart changed), agent-instructions (no instruction or decision record changed), measurements (the project has no coverage or mutation tool (plain javac, hand-written test runner)), family-sweep (no family qualified: first round, no family of findings); failed: none

## Findings without a class

### F1 major: The failed-batch test passes even when the worker keeps rendering after the failure and leaves stale replies in the pipe (tests)

`test/tiles/TilesTest.java:81` · Confidence: high

- Problem: The batch ends with TILE and the follow-up request also renders TILE, so a leftover image from the batch equals the image that the last assertion expects.
- Evidence:
  - fact: test/tiles/TilesTest.java:81 `List<TileId> batch = List.of(TILE, bad, TILE);` and :89 `assertPixels(pixelsOf(TILE), client.render(TILE));`
  - fact: With `if (!render(tile)) { return; }` in RenderWorker.renderBatch replaced by `render(tile);`, so that a failure no longer ends the batch, `java -cp "$out" tiles.TilesTest` prints `6 tests, 0 failures`.
  - fact: With the last tile of the batch changed to `new TileId(0, 0, 0)`, the same broken worker fails this test with `expected [3, 5, 2], got [0, 0, 0]`, and the reviewed code passes.
- Suggestion:

  ```java
      List<TileId> batch = List.of(TILE, bad, new TileId(0, 0, 0));
  ```

- Retest: The test fails when RenderWorker.renderBatch continues with the tiles after the failed one, and passes on the correct worker.

### F2 major: No test sends a request after a successful batch, so a client that leaves the end of the reply in the pipe passes (tests)

`test/tiles/TilesTest.java:63-71` · Confidence: high

- Problem: Both successful-batch tests close the client right after `renderAll()`. A leftover message would break the next call on the client, which is the normal use for a map view.
- Evidence:
  - fact: test/tiles/TilesTest.java:65-70 and :74-76 make one `renderAll()` call each and then close the client.
  - fact: With `BatchReader` changed to complete after the announced number of images, without reading `BATCH_END`, `java -cp "$out" tiles.TilesTest` prints `6 tests, 0 failures`.
  - fact: The test in `reproducer` passes on the reviewed code and fails on that reader with `java.io.IOException: unexpected reply 6`. So does the same test with an empty batch.
- Reproducer:

  ```java
  ByteArrayOutputStream requests = new ByteArrayOutputStream();
  DataOutputStream out = new DataOutputStream(requests);
  Frames.writeRenderBatch(out, List.of(TILE));
  Frames.writeRender(out, TILE);
  try (RenderClient client = clientFor(requests, TilesTest::pixelsOf)) {
    client.renderAll(List.of(TILE));
    assertPixels(pixelsOf(TILE), client.render(TILE));
  }
  ```

- Proposed solution: Add this case for a batch with tiles and for an empty one.
- Retest: Tests render a tile on the same client after a successful batch with tiles and after a successful empty batch, and get the pixels of that tile. While the reply ends in a marker such as BATCH_END, both fail when the client returns without reading it.

### F3 minor: No test checks that the worker reads the whole batch request before it replies (tests)

`src/tiles/RenderWorker.java:35` · Confidence: high

- Problem: The commit message gives this order as the reason that neither process blocks on a full pipe. A worker that reads and renders tile by tile deadlocks once the request and the replies both exceed the pipe buffers, which takes thousands of tiles; the largest batch in the tests has three.
- Evidence:
  - fact: Commit message: "The worker reads the complete request before it replies, so neither process blocks on a full pipe while the other one writes."
  - fact: With `renderBatch` changed to read each TileId just before it renders it, and to skip the rest of the request after a failure, `java -cp "$out" tiles.TilesTest` prints `6 tests, 0 failures`. Without that skip, `failed batch leaves the client usable` fails with `unexpected request 0`, so the tests catch only the simplest form of this mistake.
  - fact: With that worker in a real process, `renderAll()` returns for 5000 tiles and hangs for 20000 (stopped after 40 s). The reviewed code returns all 20000 images.
  - fact: The test in `reproducer` passes on the reviewed code and fails with `expected 0, got 3813` on a worker that reads tile by tile.
- Reproducer:

  ```java
  ByteArrayOutputStream requests = new ByteArrayOutputStream();
  Frames.writeRenderBatch(new DataOutputStream(requests), Collections.nCopies(1000, TILE));
  ByteArrayInputStream in = new ByteArrayInputStream(requests.toByteArray());
  List<Integer> unread = new ArrayList<>();
  Renderer renderer = tile -> {
    unread.add(in.available());
    return pixelsOf(tile);
  };
  new RenderWorker(renderer, in, new ByteArrayOutputStream()).run();
  assertEquals(0, unread.get(0)); // bytes of the request still unread at the first render
  ```

- Proposed solution: Add a test that observes the order of reading and rendering, with a request larger than the 8 KiB buffer of the worker's BufferedInputStream. It can run in one process.
- Retest: A test with a request larger than the worker's input buffer passes on a worker that reads the whole request first, and fails on one that reads each tile just before it renders it, also where that worker skips the rest of the request after a failure.

### F4 minor: No test checks that `renderAll()` fails on a reply with an unexpected message (tests)

`src/tiles/BatchReader.java:41-42` · Confidence: high

- Problem: A reader that skips such a message, and may return images from a stream that is out of step, passes the suite.
- Evidence:
  - fact: src/tiles/BatchReader.java:42 `throw new IOException("unexpected reply " + type + " in state " + state);` is the only handling of an invalid transition.
  - fact: With that `throw` replaced by `return;`, `java -cp "$out" tiles.TilesTest` prints `6 tests, 0 failures`.
  - fact: The test in `reproducer`, and the same test with the message after the first of two images, pass on the reviewed code and fail on that reader with `expected java.io.IOException, nothing was thrown`.
- Reproducer:

  ```java
  ByteArrayOutputStream requests = new ByteArrayOutputStream();
  Frames.writeRenderBatch(new DataOutputStream(requests), List.of(TILE));
  ByteArrayOutputStream replies = new ByteArrayOutputStream();
  replies.write(Frames.RENDER); // a request type, never valid in a reply
  new RenderWorker(TilesTest::pixelsOf, new ByteArrayInputStream(requests.toByteArray()), replies).run();
  try (RenderClient client =
      new RenderClient(new ByteArrayInputStream(replies.toByteArray()), new ByteArrayOutputStream())) {
    assertThrows(IOException.class, () -> client.renderAll(List.of(TILE)));
  }
  ```

- Proposed solution: Add this case, and one with the unexpected message after the first image of a batch. Let the rest of a valid reply follow the wrong message: at the end of the input the reader throws EOFException, which is also an IOException and would hide the skipped message. A test through `RenderClient` with a request type as the wrong message holds whether or not the reply has begin and end markers.
- Retest: Tests give `renderAll()` a reply with an unexpected message type before the first image, and one with it after the first image, each followed by the rest of a valid reply. Both expect an IOException, and both fail when the client skips the unexpected message.

### F5 minor: `BatchReader`, `BATCH_BEGIN`, and `BATCH_END` can go: the client knows how many tiles it requested and can read that many replies in a loop (simplicity)

`src/tiles/BatchReader.java:24-44` · Confidence: high

- Problem: The reader also repeats how `render()` reads `IMAGE` and `FAILED`, so a change to either reply has to be made in two places.
- Evidence:
  - fact: The worker sends either one `IMAGE` per requested tile or a `FAILED` that ends the reply (src/tiles/RenderWorker.java:42-50), so the client can find the end of the reply without a marker.
  - fact: The count in `BATCH_BEGIN` only sets the initial capacity of the list (src/tiles/BatchReader.java:33). `BatchReader` never compares it with the number of images read or with the number requested.
  - fact: `BatchReader` handles `IMAGE` and `FAILED` with the same two calls as `render()`: `Frames.readPixels(in)` and `throw new RenderException(in.readUTF())` (src/tiles/BatchReader.java:35-38, src/tiles/RenderClient.java:46-47).
  - fact: With `renderAll()` reading one reply per requested tile in a loop, and `BatchReader` and both markers removed, all 6 tests of `tiles.TilesTest` pass unchanged, including the empty batch and the failed batch. The change to `src` then adds 60 lines instead of 113.
  - fact: The commit message describes the state machine and gives no reason for the markers.
- Proposed solution: Move the reply `switch` of `render()` into a private `readImage()`, call it once per requested tile in `renderAll()`, and delete `BatchReader`, `BATCH_BEGIN`, `BATCH_END`, and their write methods. `renderBatch()` in the worker keeps its loop. The Javadoc of `RENDER_BATCH` and the commit message drop the markers and the state machine.
- Retest: One method reads `IMAGE` and `FAILED` for both `render()` and `renderAll()`, the reply has no marker that the client does not need, and the batch tests (request order, empty batch, failure followed by a successful `render()`) pass. Alternatively, the author names a case that needs the markers.

### F6 minor: How much time does `renderAll()` save over calling `render()` in a loop? The commit message justifies the change by speed and gives no number (question) (change-description, problem-fit)

`src/tiles/RenderClient.java:57-61` · Confidence: medium

- Problem: The saving is the only stated reason for the new messages and for a call that returns no image until the last tile is done. If rendering takes most of the time, that trade may not be worth it.
- Evidence:
  - fact: Commit message of 476037f: "A map view needs dozens of tiles, and render() waits for each one before it sends the next request, so the worker sits idle between tiles." It states no measurement.
  - fact: The worker renders the tiles of a batch one after another (src/tiles/RenderWorker.java:42-50).
  - fact: 48 tiles at zoom 10, warmed-up workers, 300 rounds in rotating order, three runs: median 41951, 44511, and 33698 us with `render()` in a loop, against 35688, 37665, and 33130 us with `renderAll()`, which is 2% to 15% less. The 10th percentiles differ by 1% to 2%.
  - fact: In the same runs, a loop over `render()` split across four `RenderClient` instances took a median of 12890 to 16302 us.
  - fact: The machine was under load from other work (load average about 20 on 16 processors), so these numbers do not give the saving on an idle machine.
  - inference: Batching saves only the waits between tiles, and rendering is the larger part of the time.
- To check:

  ```java
  List<TileId> tiles = new ArrayList<>();
  for (int i = 0; i < 48; i++) {
    tiles.add(new TileId(10, i, i));
  }
  try (RenderClient client = RenderClient.start()) {
    // Repeat both forms 200 times to warm up, then time 300 rounds in alternating order.
    long start = System.nanoTime();
    for (TileId tile : tiles) {
      client.render(tile);
    }
    long afterSingle = System.nanoTime();
    client.renderAll(tiles);
    long afterBatch = System.nanoTime();
    // medians of one run on a loaded machine: render() 41951 us, renderAll() 35688 us
  }
  ```

- Proposed solution: Measure both forms for a typical map view on an otherwise idle machine, and add the result to the commit message with the tile count. If the saving is too small for the need, several workers would reduce the larger part.
- Retest: The author gives the time of both forms for a stated number of tiles, and the commit message carries it. A saving that matters for a map view settles the question, and so does another reason for the batch request, stated in the commit message. A saving within the noise with no other reason means that the change lacks support.

### F7 nit: The sentence about `renderAll` separates "they exchange" from the caller and the worker it refers to (docs-pages)

`README.md:7-8` · Confidence: high

- Evidence:
  - fact: README.md:6 ends in "the caller and the worker are always the same build", and README.md:8 reads "`Frames` defines the messages that they exchange". At the base revision the two lines were adjacent; the change inserts line 7, whose nouns are `renderAll`, tiles, and a request.
- Suggestion:

  ```markdown
  `Frames` defines the messages that they exchange over the standard input and output of the worker.
  `renderAll` renders a list of tiles with one request, which avoids a round trip per tile.
  ```

- Retest: In the README, the sentence with "they exchange" directly follows a sentence that names the caller and the worker, or names both itself.
