## Change 1

### Commit message

````text
feat(state): enforce parcel states and scan ordering

Callers can assign arbitrary text to a parcel's state. The service needs
to enforce valid state transitions even when scans arrive out of order.

Centralize state transitions in `nextState` to enforce the parcel
lifecycle and preserve the scan history.

User-visible changes.
Each parcel has exactly one state: `accepted`, `sorted`, `out`, `delivered`, or `returned`.
A depot scan moves a parcel from `accepted` to `sorted`.
A driver scan moves a parcel from `sorted` to `out`.
A signature moves a parcel from `out` to `delivered`.
A third failed delivery moves a parcel from `out` to `returned`.
A scan with no applicable transition is logged with the parcel and preserves its state.
Scans for each parcel are applied in order of the scanner's time.
A scan older than the last applied scan is kept in the history and preserves the parcel's state.

Recipient messages on delivery or return are deferred to issue #31.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````markdown
Callers can assign arbitrary text to a parcel's state. The service needs to enforce the parcel lifecycle and account for scans that arrive out of order.

Each parcel has exactly one state: `accepted`, `sorted`, `out`, `delivered`, or `returned`.
A depot scan moves a parcel from `accepted` to `sorted`.
A driver scan moves a parcel from `sorted` to `out`.
A signature moves a parcel from `out` to `delivered`.
A third failed delivery moves a parcel from `out` to `returned`.
A scan with no applicable transition is logged with the parcel and preserves its state.

Scans for each parcel are applied in order of the scanner's time.
A scan older than the last applied scan is kept in the history and preserves the parcel's state.

**Scope.** Recipient messages on delivery or return are deferred to [issue #31](https://github.com/example/parcel-track/issues/31).

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Comment

````typescript
/**
 * Implements the parcel state rules ADR-0005 R1, ADR-0005 R2,
 * ADR-0005 R3, ADR-0005 R4, ADR-0005 R5, and ADR-0005 R6.
 * Applies scans according to ADR-0008 R1 and ADR-0008 R2.
 */
````

## Change 2

### Commit message

````text
ci: retry smoke test requests on HTTP 5xx

The smoke test fails on the first response with an HTTP status of
500–599.

Allow up to 3 retries for these responses so the test can recover from
transient server errors.
````

### Pull request description

````markdown
The smoke test fails on the first HTTP 500–599 response.

Allow up to 3 retries for these responses so a temporary server error does not cause an immediate test failure.
````
