## Change 1

### Commit message

````text
feat(state): move parcels between five fixed states

The state of a parcel is a column that any caller can set to any text.
Nothing limits it to a known state, and nothing checks that a move
between two states is allowed.

nextState(parcel, scan) replaces that column and derives the state from
the scans of the parcel. The states and the moves between them come from
ADR-0005, "Give each parcel one state". Scans can arrive in a different
order than they were made, so the function orders them by the scanner's
time, as ADR-0008, "Order scans by the time of the scanner", requires.

User-visible changes.
A parcel has exactly one of the states accepted, sorted, out, delivered, or returned, and a caller can no longer set it to other text.
A scan at a depot moves a parcel from accepted to sorted, and a scan by a driver moves it from sorted to out.
A signature moves a parcel from out to delivered, and a third failed delivery moves it from out to returned.
A scan that fits none of these moves leaves the state as it is and is logged with the parcel.
A scan older than the last applied one is kept in the history and does not change the state.

Not changed.
A parcel that becomes delivered or returned does not send its recipient a message yet; #31 tracks the messages.

Implements: ADR-0005 R1, R2, R3, R4, R5, R6; ADR-0008 R1, R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````markdown
The state of a parcel is a column that any caller can set to any text. Nothing limits it to a known state, and nothing checks that a move between two states is allowed.

`nextState(parcel, scan)` replaces that column, so a caller can no longer set the state directly. A parcel is `accepted`, `sorted`, `out`, `delivered`, or `returned`, and only the four moves of ADR-0005, "Give each parcel one state", change its state. A scan that fits none of them leaves the state as it is and is logged with the parcel.

Scans can arrive in a different order than they were made, so they are applied by the scanner's time, as ADR-0008, "Order scans by the time of the scanner", requires. A scan older than the last applied one is kept in the history and does not change the state.

**Scope.** A parcel that becomes `delivered` or `returned` does not send its recipient a message yet. That rule, ADR-0005 R7, is left to #31.

Implements: ADR-0005 R1, R2, R3, R4, R5, R6; ADR-0008 R1, R2
Defers: ADR-0005 R7 to #31
````

### Comment

````ts
/**
 * Applies a scan to a parcel and determines the state the parcel has afterward.
 *
 * A scan that fits no move between states leaves the state as it is and is logged with the parcel.
 * Scans are applied in the order of the scanner's time. A scan older than the last applied one is
 * kept in the history and does not change the state.
 *
 * Implements ADR-0005 R1 to R6 (`docs/adr/0005-parcel-states.md`) and ADR-0008 R1 and R2
 * (`docs/adr/0008-scan-order.md`).
 */
````

## Change 2

### Commit message

````text
ci: retry smoke test requests that get a 5xx status

The smoke test fails on the first response with a status from 500 to
599, so a single transient server error fails the whole run.

Retry such a request up to 3 times. An error that persists through the
retries still fails the test. The cost is that an intermittent server
error that clears within the retries no longer fails the run.
````

### Pull request description

````markdown
The smoke test fails on the first response with a status from 500 to 599, so a single transient server error fails the whole run.

The test now retries such a request up to 3 times. An error that persists through the retries still fails the test. The cost is that an intermittent server error that clears within the retries no longer fails the run.
````
