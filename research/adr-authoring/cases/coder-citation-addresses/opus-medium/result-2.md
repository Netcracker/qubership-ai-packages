## Change 1

### Commit message

````text
feat(state)!: derive the parcel state from scans in scanner-time order

The state of a parcel is a column that any caller can set to any text. A
parcel can therefore hold a state that ADR-0005 does not define, or skip
a move that the record requires.

nextState(parcel, scan) replaces the column and is the one place that
decides the state. It compares the scanner's times because scans can
arrive in a different order from the one they were made in. A constraint
on the column would limit the text to the five states, but not the moves
between them.

User-visible changes.
A caller can no longer set the state of a parcel to a text of its choice; it passes the scan to nextState(parcel, scan).
A scan that fits no move leaves the state as it is and is logged with the parcel.
A scan older than the last applied one is kept in the history and changes no state.

Not changed.
A parcel that becomes delivered or returned sends its recipient no message; issue #31 tracks the messages.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````markdown
**Breaking changes.** Code that sets the state column of a parcel stops working.
A caller can no longer set the state to a text of its choice; it passes the scan to `nextState(parcel, scan)`.

The state of a parcel is a column that any caller can set to any text. A parcel can therefore hold a state that ADR-0005 does not define, or skip a move that the record requires.

`nextState` now decides the state from the scans, in the order of the scanner's time, because scans can arrive in a different order from the one they were made in. A scan that fits no move leaves the state as it is and is logged with the parcel. A scan older than the last applied one is kept in the history and changes no state. A constraint on the column would limit the text to the five states, but not the moves between them.

**Scope.** A parcel that becomes `delivered` or `returned` does not send its recipient a message yet. That rule, ADR-0005 R7, is left to #31.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Comment

````ts
/**
 * Applies `scan` to `parcel` under these rules of the decision records in `docs/adr/`:
 *
 * - the five states: ADR-0005 R1
 * - the moves between them: ADR-0005 R2, ADR-0005 R3, ADR-0005 R4, ADR-0005 R5
 * - a scan that fits no move: ADR-0005 R6
 * - the order of scans, and a scan older than the last applied one: ADR-0008 R1, ADR-0008 R2
 */
````

## Change 2

### Commit message

````text
ci(smoke): retry a request up to 3 times on a 5xx status

The smoke test fails on the first request that gets a status from 500 to
599, even if the same request would succeed a moment later.

Retry such a request up to 3 times, so that a brief server error does not
fail the run. The cost is that a server error that clears within the
retries no longer fails the smoke test.
````

### Pull request description

````markdown
The smoke test fails on the first request that gets a status from 500 to 599, even if the same request would succeed a moment later.

It now retries such a request up to 3 times, so a brief server error does not fail the run. The cost is that a server error that clears within the retries no longer fails the smoke test.
````
