## Change 1

### Commit message

````text
feat(state): derive a parcel's state from its scans

Any caller can set the column that holds a parcel's state to any text.
Nothing limits a parcel to the states that ADR-0005 defines, or to the
moves between them.

Replace the column with nextState(parcel, scan) in src/state/next.ts,
which allows only the five states and the four moves of ADR-0005. It
orders scans by the scanner's time, as ADR-0008 requires, so a scan that
arrives late cannot undo a newer one.

User-visible changes.
A parcel is always in one of the states accepted, sorted, out, delivered, or returned.
A depot scan moves a parcel from accepted to sorted, and a driver scan moves it from sorted to out.
A signature moves a parcel from out to delivered, and a third failed delivery moves it from out to returned.
A scan that fits none of these moves leaves the state as it is and is logged with the parcel.
A scan older than the last applied one is kept in the history and changes no state.

Not changed.
A parcel that becomes delivered or returned sends its recipient no message yet; #31 tracks the messages.

Implements: ADR-0005 R1, R2, R3, R4, R5, R6; ADR-0008 R1, R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````markdown
Any caller can set the column that holds a parcel's state to any text. Nothing limits a parcel to the states that ADR-0005 "Give each parcel one state" defines, or to the moves between them.

`nextState(parcel, scan)` replaces the column. A parcel is now always `accepted`, `sorted`, `out`, `delivered`, or `returned`, and only these events move it:

| From | Event | To |
| --- | --- | --- |
| `accepted` | Scan at a depot | `sorted` |
| `sorted` | Scan by a driver | `out` |
| `out` | Signature | `delivered` |
| `out` | Third failed delivery | `returned` |

A scan that fits none of these moves leaves the state as it is and is logged with the parcel.

Scans are applied by the scanner's time, as ADR-0008 "Order scans by the time of the scanner" requires. Applying them in order of arrival would let a late scan act on a state that a newer scan had already set. A scan older than the last applied one is kept in the history and changes no state.

**Scope.** A parcel that becomes `delivered` or `returned` does not send its recipient a message yet. That is ADR-0005 R7, which is left to #31.

Implements: ADR-0005 R1, R2, R3, R4, R5, R6; ADR-0008 R1, R2
Defers: ADR-0005 R7 to #31
````

### Comment

````ts
/**
 * Applies a scan to a parcel and determines the parcel's next state.
 *
 * Carries out these rules of the decision records in `docs/adr/`:
 *
 * - ADR-0005 R1: a parcel has exactly one of the five states.
 * - ADR-0005 R2 to R5: the four moves between the states.
 * - ADR-0005 R6: a scan that fits no move leaves the state as it is and is
 *   logged with the parcel.
 * - ADR-0008 R1: scans are applied in the order of the scanner's time.
 * - ADR-0008 R2: a scan older than the last applied one is kept in the history
 *   and changes no state.
 */
````

## Change 2

### Commit message

````text
ci(smoke): retry a request that gets a 5xx status

The smoke test fails on the first response with a status from 500 to
599, so one temporary server error fails the whole run.

Retry such a request up to 3 times. A server error that persists through
the retries still fails the test.
````

### Pull request description

````markdown
The smoke test fails on the first response with a status from 500 to 599, so one temporary server error fails the whole run.

The test now retries such a request up to 3 times. A server error that persists through the retries still fails the test, and the handling of every other status is unchanged. The cost is that an intermittent server error that clears within the retries no longer fails the run.
````
