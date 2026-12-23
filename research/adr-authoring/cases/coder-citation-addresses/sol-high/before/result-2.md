## Change 1

### Commit message

````text
feat(state): apply parcel state transitions in scanner time order

Callers can write arbitrary text to the parcel state column and bypass
the required transitions between states.

Centralize state updates in nextState to enforce the rules for parcel
states and scan order.

User-visible changes.
Each parcel has exactly one of five states: accepted, sorted, out, delivered, or returned.
A depot scan moves a parcel from accepted to sorted.
A driver scan moves a parcel from sorted to out.
A signature moves a parcel from out to delivered.
A third failed delivery moves a parcel from out to returned.
A scan that matches no transition is logged with the parcel and preserves its state.
Scans for each parcel are applied in the order of the scanner's time.
A scan older than the last applied scan is kept in the history and preserves the parcel's state.

Recipient messages on delivery and return are deferred to issue #31.

Implements: ADR-0005 R1, R2, R3, R4, R5, R6; ADR-0008 R1, R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````markdown
Callers can write arbitrary text to the parcel state column and bypass the required transitions between states.

Centralize state updates in `nextState` to enforce the following rules.

- Each parcel has exactly one of five states: `accepted`, `sorted`, `out`, `delivered`, or `returned`.
- A depot scan moves a parcel from `accepted` to `sorted`.
- A driver scan moves a parcel from `sorted` to `out`.
- A signature moves a parcel from `out` to `delivered`.
- A third failed delivery moves a parcel from `out` to `returned`.
- A scan that matches no transition is logged with the parcel and preserves its state.
- Scans for each parcel are applied in the order of the scanner's time.
- A scan older than the last applied scan is kept in the history and preserves the parcel's state.

**Scope.** Sending recipient messages when parcels become `delivered` or `returned` is deferred to [issue #31](https://github.com/example/parcel-track/issues/31).

Implements: ADR-0005 R1, R2, R3, R4, R5, R6; ADR-0008 R1, R2
Defers: ADR-0005 R7 to #31
````

### Comment

````ts
// Implements ADR-0005 R1–R6 for parcel states and transitions
// and ADR-0008 R1–R2 for scan order and history.
````

## Change 2

### Commit message

````text
ci: retry smoke test requests on HTTP 5xx

The smoke test fails on the first HTTP 5xx response, even when the
server error is transient.

Retry requests that receive status codes 500–599 up to three times
to allow the smoke test to recover from transient server errors.
````

### Pull request description

````markdown
The smoke test fails on the first HTTP 5xx response, even when the server error is transient.

Retry requests that receive HTTP status codes 500–599 up to three times to allow the smoke test to recover.
````
