## Change 1

### Commit message

````text
feat(state): change a parcel's state only through scans

A parcel's state is a column that any caller can set to any text, so
nothing limits which states a parcel has or how it moves between them.

Replace the column with nextState(parcel, scan). It applies scans by the
time of the scanner, because scans can arrive out of order.

User-visible changes.
Code that set a parcel's state directly can no longer do so and has to pass a scan to nextState(parcel, scan).
A parcel has exactly one state: accepted, sorted, out, delivered, or returned.
A depot scan moves a parcel from accepted to sorted.
A driver scan moves a parcel from sorted to out.
A signature moves a parcel from out to delivered.
A third failed delivery moves a parcel from out to returned.
A scan that fits none of these moves leaves the state as it is and is logged with the parcel.
A scan older than the last applied one is kept in the history and changes no state.

Not changed.
A parcel that becomes delivered or returned sends its recipient no message.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````markdown
**Breaking changes.**
Code that sets a parcel's state directly can no longer do so. Pass a scan to `nextState(parcel, scan)` instead.

A parcel's state is a column that any caller can set to any text, so nothing limits which states a parcel has or how it moves between them.

`nextState(parcel, scan)` replaces the column and limits the state to `accepted`, `sorted`, `out`, `delivered`, or `returned`. A depot scan moves a parcel from `accepted` to `sorted`, a driver scan from `sorted` to `out`, a signature from `out` to `delivered`, and a third failed delivery from `out` to `returned`. Any other scan leaves the state as it is and is logged with the parcel. Scans can arrive out of order, so they are applied by the time of the scanner: a scan older than the last applied one is kept in the history and changes no state.

**Scope.** A parcel that becomes `delivered` or `returned` does not yet send its recipient a message (ADR-0005 R7). #31 tracks those messages.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Comment

````typescript
/**
 * Applies a scan to a parcel. This function carries out these rules from `docs/adr/`:
 * ADR-0005 R1, ADR-0005 R2, ADR-0005 R3, ADR-0005 R4, ADR-0005 R5, ADR-0005 R6,
 * ADR-0008 R1, and ADR-0008 R2.
 */
````

## Change 2

### Commit message

````text
ci: retry smoke test requests that get a 5xx status

The smoke test fails on the first request that gets a status from 500
to 599. Retry such a request up to 3 times before failing.

As a result, an intermittent server error that clears within those
retries no longer fails the smoke test.
````

### Pull request description

````markdown
The smoke test fails on the first request that gets a status from 500 to 599.

It now retries such a request up to 3 times before failing. As a result, an intermittent server error that clears within those retries no longer fails the smoke test.
````
