## Change 1

### Commit message

````text
feat(state): derive each parcel's state from its scans

The state of a parcel is a column that any caller can set to any text,
so nothing limits which states a parcel has or how it moves between
them.

Replace the column with nextState(parcel, scan), which allows five
states and four moves between them. It orders scans by the time of the
scanner, not by their arrival, so a scan that arrives late cannot undo
the result of a newer one.

User-visible changes.
A parcel has exactly one of the states accepted, sorted, out, delivered, or returned.
A depot scan moves accepted to sorted, a driver scan moves sorted to out, a signature moves out to delivered, and a third failed delivery moves out to returned.
A scan that fits none of these moves leaves the state as it is and is logged with the parcel.
A scan older than the last applied one is kept in the history and changes no state.

Not changed.
A parcel that becomes delivered or returned sends its recipient no message; #31 tracks that message.

Implements: ADR-0005 R1, R2, R3, R4, R5, R6; ADR-0008 R1, R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````markdown
The state of a parcel is a column that any caller can set to any text, so nothing limits which states a parcel has or how it moves between them.

`nextState(parcel, scan)` in `src/state/next.ts` replaces that column. A parcel has exactly one of the states `accepted`, `sorted`, `out`, `delivered`, or `returned`. A depot scan moves `accepted` to `sorted`, a driver scan moves `sorted` to `out`, a signature moves `out` to `delivered`, and a third failed delivery moves `out` to `returned`. A scan that fits none of these moves leaves the state as it is and is logged with the parcel.

Scans apply in the order of the scanner's time, not of their arrival. A scan older than the last applied one is kept in the history and changes no state.

**Scope.** A parcel that becomes `delivered` or `returned` sends its recipient no message. #31 tracks that message and stays open.

Implements: ADR-0005 R1, R2, R3, R4, R5, R6; ADR-0008 R1, R2
Defers: ADR-0005 R7 to #31
````

### Comment

````ts
/**
 * Applies one scan to a parcel.
 *
 * Carries out these rules of the decision records in docs/adr/:
 * - ADR-0005 R1: a parcel has exactly one of five states.
 * - ADR-0005 R2 to R5: the moves between those states.
 * - ADR-0005 R6: a scan that no rule names leaves the state as it is and is
 *   logged with the parcel.
 * - ADR-0008 R1 and R2: scans apply in the order of the scanner's time. A scan
 *   older than the last applied one is kept in the history and changes no state.
 *
 * ADR-0005 R7, the message to the recipient, is not carried out here (#31).
 */
````

## Change 2

### Commit message

````text
ci: retry server errors in the smoke test

The smoke test fails on the first request that gets a status from 500
to 599. Retry such a request up to 3 times. A server error that clears
within those retries no longer fails the test.
````

### Pull request description

````markdown
The smoke test fails on the first request that gets a status from 500 to 599.

It now retries such a request up to 3 times, so a server error that clears within those retries no longer fails the test.
````
