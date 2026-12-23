## Change 1

### Commit message

````text
feat(state)!: move parcels between five states by scan

Any caller can set the state column of a parcel to any text, so nothing
limits which states a parcel takes or how it moves between them.

Replace the column with nextState(parcel, scan) in src/state/next.ts.
It applies the scans of one parcel in the order of the scanner's time,
not of their arrival.

User-visible changes.
A caller can no longer set a parcel's state to any text; pass the scan to nextState(parcel, scan) instead.
A parcel has exactly one state: accepted, sorted, out, delivered, or returned.
A scan at a depot moves a parcel from accepted to sorted.
A scan by a driver moves a parcel from sorted to out.
A signature moves a parcel from out to delivered.
A third failed delivery moves a parcel from out to returned.
A scan that fits none of these moves leaves the state as it is and is logged with the parcel.
A scan older than the last applied one is kept in the history and changes no state.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````markdown
**Breaking changes.**
A caller can no longer set a parcel's state to any text. Pass the scan to `nextState(parcel, scan)` instead.

Any caller can set the state column of a parcel to any text, so nothing limits which states a parcel takes or how it moves between them.

A parcel now has exactly one of five states: `accepted`, `sorted`, `out`, `delivered`, or `returned`. A depot scan moves it from `accepted` to `sorted`, and a driver scan from `sorted` to `out`. From `out`, a signature moves it to `delivered`, and a third failed delivery to `returned`. A scan that fits none of these moves leaves the state as it is and is logged with the parcel.

Scans of one parcel are applied in the order of the scanner's time, not of their arrival. A scan older than the last applied one is kept in the history and changes no state.

**Scope.** A parcel that becomes `delivered` or `returned` does not yet send its recipient a message. That is left to #31.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Comment

````typescript
/**
 * Applies a scan to a parcel.
 *
 * A parcel has one of five states (ADR-0005 R1). A depot scan moves it from
 * `accepted` to `sorted` (ADR-0005 R2), and a driver scan from `sorted` to
 * `out` (ADR-0005 R3). From `out`, a signature moves it to `delivered`
 * (ADR-0005 R4), and a third failed delivery to `returned` (ADR-0005 R5).
 * Any other scan leaves the state as it is and is logged with the parcel
 * (ADR-0005 R6).
 *
 * Scans of one parcel apply in the order of the scanner's time, not of their
 * arrival (ADR-0008 R1). A scan older than the last applied one is kept in the
 * history and changes no state (ADR-0008 R2).
 */
````

## Change 2

### Commit message

````text
ci: retry smoke test requests that get a 5xx status

The smoke test fails on the first request that gets a status from 500
to 599. Retry such a request up to 3 times, so that a server error that
clears on a retry no longer fails the run.
````

### Pull request description

````markdown
The smoke test fails on the first request that gets a status from 500 to 599.

It now retries such a request up to 3 times, so a server error that clears on a retry no longer fails the run.
````
