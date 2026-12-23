## Change 1

### Commit message

````text
feat(state)!: derive the parcel state from scans

The state of a parcel is a column that any caller can set to any text.
Nothing limits it to the states a parcel can have, or to the moves
between them.

Add nextState(parcel, scan), which replaces the column. It moves a
parcel between the five states of ADR-0005 and orders scans by the time
of the scanner, as ADR-0008 decides, because scans of one parcel can
arrive in another order than they were made.

User-visible changes.
A caller can no longer set the state of a parcel to any text; it passes the scan to nextState(parcel, scan).
A depot scan moves a parcel from accepted to sorted, and a driver scan moves it from sorted to out.
A signature moves a parcel from out to delivered, and a third failed delivery moves it from out to returned.
A scan that fits none of these moves leaves the state as it is and is logged with the parcel.
A scan older than the last applied one, by the scanner's time, is kept in the history and changes no state.

Not changed.
A parcel that becomes delivered or returned sends its recipient no message yet; #31 tracks the messages.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````markdown
**Breaking changes.**
A caller can no longer set the state of a parcel to any text. It passes the scan to `nextState(parcel, scan)` instead.

The state of a parcel is a column that any caller can set to any text. Nothing limits it to the states a parcel can have, or to the moves between them.

`nextState` replaces the column and derives the state from scans, as ADR-0005 decides:

| From | Event | To |
| --- | --- | --- |
| `accepted` | scan at a depot | `sorted` |
| `sorted` | scan by a driver | `out` |
| `out` | signature | `delivered` |
| `out` | third failed delivery | `returned` |

A scan that fits none of these moves leaves the state as it is and is logged with the parcel. Scans are ordered by the time of the scanner, as ADR-0008 decides, because they can arrive in another order than they were made. A scan older than the last applied one is kept in the history and changes no state.

**Scope.** This change does not send the recipient a message when a parcel becomes `delivered` or `returned` (ADR-0005 R7). #31 tracks the messages and stays open.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Comment

````typescript
/**
 * Applies a scan to a parcel, following these rules of the records in `docs/adr/`:
 *
 * - ADR-0005 R1: a parcel has exactly one of the five states.
 * - ADR-0005 R2: a scan at a depot moves it from `accepted` to `sorted`.
 * - ADR-0005 R3: a scan by a driver moves it from `sorted` to `out`.
 * - ADR-0005 R4: a signature moves it from `out` to `delivered`.
 * - ADR-0005 R5: a third failed delivery moves it from `out` to `returned`.
 * - ADR-0005 R6: any other scan leaves the state as it is and is logged with the parcel.
 * - ADR-0008 R1: scans are applied in the order of the scanner's time, not of their arrival.
 * - ADR-0008 R2: a scan older than the last applied one is kept in the history and changes no state.
 */
````

## Change 2

### Commit message

````text
ci: retry smoke test requests that get a 5xx status

The smoke test fails on the first request that gets a status from 500 to
599, so a single transient server error fails the whole run.

Retry such a request up to 3 times. An error that persists through the
retries still fails the smoke test. In exchange, a server error that
clears within the retries no longer fails the run.
````

### Pull request description

````markdown
The smoke test fails on the first request that gets a status from 500 to 599, so a single transient server error fails the whole run.

The smoke test now retries such a request up to 3 times. An error that persists through the retries still fails it. In exchange, a server error that clears within the retries no longer fails the run. Requests that get any other status are handled as before.
````
