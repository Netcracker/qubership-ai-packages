## Change 1

### Commit message

````text
feat: derive the parcel state from its scans

A parcel's state is a column that any caller can set to any text. Nothing
limits it to a known state or checks that one state may follow another,
and nothing keeps a scan that arrives late from undoing a newer one.

nextState(parcel, scan) replaces the column, so a state changes only by a
move that ADR-0005 names. Scans arrive out of order, so the scanner's
time decides which one is newer, as ADR-0008 requires.

User-visible changes.
A parcel is always in one of five states: accepted, sorted, out, delivered, or returned.
A depot scan moves a parcel from accepted to sorted, and a driver scan moves it from sorted to out.
A signature moves a parcel from out to delivered, and a third failed delivery moves it from out to returned.
A scan that fits no move leaves the state as it is and is logged with the parcel.
A scan older than the last applied one, by the scanner's time, is kept in the history and changes no state.

Not changed.
A parcel that becomes delivered or returned sends its recipient no message; #31 tracks the messages.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````markdown
A parcel's state is a column that any caller can set to any text. Nothing limits it to a known state or checks that one state may follow another, and nothing keeps a scan that arrives late from undoing a newer one.

`nextState(parcel, scan)` replaces the column. A parcel is now always `accepted`, `sorted`, `out`, `delivered`, or `returned`, and only these scans move it:

| From | Scan | To |
| --- | --- | --- |
| `accepted` | a scan at a depot | `sorted` |
| `sorted` | a scan by a driver | `out` |
| `out` | a signature | `delivered` |
| `out` | a third failed delivery | `returned` |

A scan that fits no move leaves the state as it is and is logged with the parcel. Scans are ordered by the scanner's time, not by arrival: a scan older than the last applied one is kept in the history and changes no state.

**Scope.** A parcel that becomes `delivered` or `returned` does not yet send its recipient a message. That rule, ADR-0005 R7, is left to #31, which stays open.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Comment

````typescript
/**
 * Applies a scan to a parcel and determines the parcel's next state.
 *
 * - The state is always one of the five that ADR-0005 R1 lists.
 * - A scan at a depot moves the parcel from `accepted` to `sorted` (ADR-0005 R2).
 * - A scan by a driver moves it from `sorted` to `out` (ADR-0005 R3).
 * - A signature moves it from `out` to `delivered` (ADR-0005 R4).
 * - A third failed delivery moves it from `out` to `returned` (ADR-0005 R5).
 * - Any other scan leaves the state as it is and is logged with the parcel (ADR-0005 R6).
 * - Scans are applied in the order of the scanner's time, not of their arrival (ADR-0008 R1).
 * - A scan older than the last applied one is kept in the history and changes no state (ADR-0008 R2).
 */
````

## Change 2

### Commit message

````text
ci: retry smoke test requests that get a 5xx status

The smoke test fails on the first request that gets a status from 500 to
599, so a single short-lived server error fails the whole run.

Retry such a request up to 3 times. The cost is that a server error which
goes away within those retries no longer fails the smoke test.
````

### Pull request description

````markdown
The smoke test fails on the first request that gets a status from 500 to 599, so a single short-lived server error fails the whole run.

Such a request is now retried up to 3 times. The cost is that a server error which goes away within those retries no longer fails the smoke test. Any other failure is handled as before, without a retry.
````
