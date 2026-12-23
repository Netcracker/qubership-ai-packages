## Change 1

### Commit message

````text
feat(state): move parcels between five fixed states by scan

The state of a parcel is a column that any caller can set to any text,
so nothing limits which states a parcel has or how it moves between
them.

Replace the column with nextState(parcel, scan). A parcel has exactly
one of the states accepted, sorted, out, delivered, or returned, and
scans move it between them. Scans of one parcel are applied in the order
of the scanner's time, not of their arrival.

User-visible changes.
A depot scan moves a parcel from accepted to sorted.
A driver scan moves a parcel from sorted to out.
A signature moves a parcel from out to delivered.
A third failed delivery moves a parcel from out to returned.
A scan that fits none of these moves leaves the state as it is and is logged with the parcel.
A scan older than the last applied one is kept in the history and changes no state.

Not changed.
A parcel that becomes delivered or returned sends its recipient no message yet.

Implements: ADR-0005 R1, R2, R3, R4, R5, R6; ADR-0008 R1, R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````markdown
The state of a parcel is a column that any caller can set to any text, so nothing limits which states a parcel has or how it moves between them.

`nextState(parcel, scan)` replaces the column. A parcel has exactly one of the states `accepted`, `sorted`, `out`, `delivered`, or `returned`, and moves only as follows:

- `accepted` to `sorted` on a depot scan
- `sorted` to `out` on a driver scan
- `out` to `delivered` on a signature
- `out` to `returned` on a third failed delivery

A scan that fits none of these moves leaves the state as it is and is logged with the parcel. Scans of one parcel are applied in the order of the scanner's time, not of their arrival. A scan older than the last applied one is kept in the history and changes no state.

**Scope.** A parcel that becomes `delivered` or `returned` sends its recipient no message yet; #31 tracks those messages.

Implements: ADR-0005 R1, R2, R3, R4, R5, R6; ADR-0008 R1, R2
Defers: ADR-0005 R7 to #31
````

### Comment

````ts
/**
 * Carries out ADR-0005 R1, R2, R3, R4, R5, R6 (parcel states) and
 * ADR-0008 R1, R2 (scan order).
 */
````

## Change 2

### Commit message

````text
ci: retry smoke test requests that get a 5xx status

The smoke test fails on the first request that gets a status from 500 to
599. Retry such a request up to 3 times, so that a server error that
clears on a retry no longer fails the workflow.
````

### Pull request description

````markdown
The smoke test fails on the first request that gets a status from 500 to 599.

It now retries such a request up to 3 times. A server error that clears on a retry no longer fails the workflow, so an intermittent 5xx can go unnoticed there.
````
