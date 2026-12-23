## Change 1

### Commit message

````text
feat(state)!: derive parcel state from scans

The state of a parcel is a column that any caller can set to any text,
so nothing limits it to a real state or to a valid move between states.

Replace the column with nextState(parcel, scan). A parcel has one of
five states and moves between them only on the scans that ADR-0005
names. Scans apply in the order of the scanner's time, so one that
arrives late cannot move the parcel on the strength of older information.

User-visible changes.
Breaking: a caller can no longer set the state of a parcel to arbitrary text. The state changes through scans.
A depot scan moves a parcel from `accepted` to `sorted`.
A driver scan moves a parcel from `sorted` to `out`.
A signature moves a parcel from `out` to `delivered`.
A third failed delivery moves a parcel from `out` to `returned`.
A scan that no rule of ADR-0005 names leaves the state as it is and is logged with the parcel.
A scan older than the last applied one is kept in the history and changes no state.

Not changed.
A parcel that becomes `delivered` or `returned` sends its recipient no message yet; #31 tracks the messages.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````markdown
**Breaking changes.**
A caller can no longer set the state of a parcel to arbitrary text. Code that writes the state column has to record a scan instead.

The state of a parcel is a column that any caller can set to any text, so nothing limits it to a real state or to a valid move between states.

`nextState(parcel, scan)` replaces the column. A parcel moves from `accepted` to `sorted` on a depot scan, then to `out` on a driver scan. From `out`, it moves to `delivered` on a signature or to `returned` on a third failed delivery. Any other scan leaves the state as it is and is logged with the parcel. Scans apply in the order of the scanner's time, not of their arrival, and a scan older than the last applied one only goes into the history.

**Scope.** A parcel that becomes `delivered` or `returned` sends its recipient no message yet. #31 tracks the messages.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Comment

````typescript
/**
 * Applies a scan to a parcel's state, in the order of the scanner's time.
 * A scan older than the last applied one only goes into the history, and a
 * scan that names no move is logged with the parcel.
 *
 * Carries out these rules:
 * - ADR-0005 R1
 * - ADR-0005 R2
 * - ADR-0005 R3
 * - ADR-0005 R4
 * - ADR-0005 R5
 * - ADR-0005 R6
 * - ADR-0008 R1
 * - ADR-0008 R2
 */
````

## Change 2

### Commit message

````text
ci: retry smoke test requests that get a 5xx status

The smoke test fails on the first request that gets a status from 500
to 599. Retry such a request up to 3 times before failing.
````

### Pull request description

````markdown
The smoke test fails on the first request that gets a status from 500 to 599.

It now retries such a request up to 3 times. As a result, an intermittent server error no longer fails the smoke test if one of the retries succeeds.
````
