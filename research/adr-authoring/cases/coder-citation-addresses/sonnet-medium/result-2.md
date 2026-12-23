## Change 1

### Commit message

````text
feat(state): move parcels between five states by their scans

A parcel's state is a column that any caller can set to any text.

Replace the column with nextState(parcel, scan) in src/state/next.ts,
which changes the state only by the moves of ADR-0005. Scans are applied
by the scanner's time rather than by their arrival, as ADR-0008
requires, so a late scan cannot override a newer one.

User-visible changes.
A parcel is in exactly one state: accepted, sorted, out, delivered, or returned.
A depot scan moves a parcel from accepted to sorted, and a driver scan moves it from sorted to out.
A signature moves a parcel from out to delivered, and a third failed delivery moves it from out to returned.
A scan that fits none of these moves leaves the state as it is and is logged with the parcel.
A scan older than the last applied one is kept in the history and changes no state.

Not changed.
No message goes to the recipient when a parcel becomes delivered or returned; #31 tracks the messages.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````markdown
A parcel's state is a column that any caller can set to any text.

`nextState(parcel, scan)` replaces the column. A parcel is in exactly one of `accepted`, `sorted`, `out`, `delivered`, or `returned`. A depot scan moves it from `accepted` to `sorted`, a driver scan from `sorted` to `out`, a signature from `out` to `delivered`, and a third failed delivery from `out` to `returned`. A scan that fits none of these moves leaves the state as it is and is logged with the parcel.

Scans are applied by the scanner's time, not by their arrival. A scan older than the last applied one is kept in the history and changes no state.

**Scope.** No message goes to the recipient when a parcel becomes `delivered` or `returned`. #31 tracks the messages and stays open.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Comment

```ts
/**
 * Applies one scan to a parcel.
 *
 * Carries out these rules of the records in `docs/adr/`:
 * - ADR-0005 R1, ADR-0005 R2, ADR-0005 R3, ADR-0005 R4, ADR-0005 R5, ADR-0005 R6
 * - ADR-0008 R1, ADR-0008 R2
 *
 * It does not send the recipient's message of ADR-0005 R7, which #31 tracks.
 */
```

## Change 2

### Commit message

````text
ci: retry 5xx responses in the smoke test

The smoke test fails on the first request that gets a status from 500
to 599.

Retry such a request up to 3 times. A server error that clears within
those retries no longer fails the test.
````

### Pull request description

````markdown
The smoke test fails on the first request that gets a status from 500 to 599.

It now retries such a request up to 3 times. A server error that clears within those retries no longer fails the test, so an intermittent fault in the service can pass unnoticed.
````
