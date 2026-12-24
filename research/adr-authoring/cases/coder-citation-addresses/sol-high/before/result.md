## Change 1

### Commit message

````text
feat(state): enforce parcel state transitions and scan order

The parcel state column accepts arbitrary text from callers, allowing
them to bypass the rules for parcel state and scan order.

Derive the next state from the parcel and scan in nextState to enforce
the rules in ADR-0005 and ADR-0008.

User-visible changes.
Each parcel has exactly one state: accepted, sorted, out, delivered, or returned.
A depot scan moves a parcel from accepted to sorted.
A driver scan moves a parcel from sorted to out.
A signature moves a parcel from out to delivered.
A third failed delivery moves a parcel from out to returned.
A scan that matches no transition rule is logged with the parcel and preserves its state.
Scans for each parcel are applied in order of the scanner's time.
A scan older than the last applied scan is kept in the history and preserves the parcel's state.

Recipient messages on delivery or return are tracked in issue #31.

Implements: ADR-0005 R1, R2, R3, R4, R5, R6; ADR-0008 R1, R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````markdown
The parcel state column accepts arbitrary text from callers, allowing them to
bypass the rules for parcel state and scan order.

Each parcel now has exactly one state: `accepted`, `sorted`, `out`, `delivered`,
or `returned`. The state transitions follow ADR-0005.

- A depot scan moves a parcel from `accepted` to `sorted`.
- A driver scan moves a parcel from `sorted` to `out`.
- A signature moves a parcel from `out` to `delivered`.
- A third failed delivery moves a parcel from `out` to `returned`.
- A scan that matches no transition rule is logged with the parcel and preserves its state.

Scans for each parcel are applied in order of the scanner's time, as required
by ADR-0008. A scan older than the last applied scan is kept in the history
and preserves the parcel's state.

**Scope.** The work to send recipient messages on delivery or return remains
open in [issue #31](https://github.com/example/parcel-track/issues/31).

Implements: ADR-0005 R1, R2, R3, R4, R5, R6; ADR-0008 R1, R2
Defers: ADR-0005 R7 to #31
````

### Comment

````typescript
// Implements ADR-0005 R1–R6 and ADR-0008 R1–R2.
````

## Change 2

### Commit message

````text
ci: retry smoke test requests on HTTP 5xx responses

The smoke test fails on the first HTTP 5xx response, even when the
server error is transient.

Retry requests that receive HTTP statuses 500–599 up to three times
to allow the smoke test to recover from transient server errors.
````

### Pull request description

````markdown
The smoke test fails on the first HTTP 5xx response, even when the server
error is transient.

Retry requests that receive HTTP statuses 500–599 up to three times
to allow the smoke test to recover from transient server errors.
````
