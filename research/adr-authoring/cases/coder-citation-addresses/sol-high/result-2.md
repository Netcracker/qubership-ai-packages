## Change 1

### Commit message

````text
feat(state): enforce parcel state transitions in scanner-time order

Any caller can set the parcel's state column to arbitrary text. The
parcel state rules require a single defined state and transitions
determined by scans.

Centralize state updates in nextState so the same rules apply to
every scan.

User-visible changes.
Each parcel has exactly one of five states: accepted, sorted, out, delivered, or returned.
A depot scan moves a parcel from accepted to sorted.
A driver scan moves a parcel from sorted to out.
A signature moves a parcel from out to delivered.
A third failed delivery moves a parcel from out to returned.
A scan that matches no transition rule preserves the parcel's state and is logged with the parcel.
Scans for each parcel are applied in the order of the scanner's time.
A scan older than the last applied scan is retained in history alone.

Recipient messages for delivery and return are deferred to issue #31.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````markdown
Any caller can set the parcel's state column to arbitrary text. The parcel state rules require a single defined state and transitions determined by scans.

Centralize state updates in `nextState` so the same rules apply to every scan.

Each parcel has exactly one of five states: `accepted`, `sorted`, `out`, `delivered`, or `returned`.
- A depot scan moves a parcel from `accepted` to `sorted`.
- A driver scan moves a parcel from `sorted` to `out`.
- A signature moves a parcel from `out` to `delivered`.
- A third failed delivery moves a parcel from `out` to `returned`.
- A scan that matches no transition rule preserves the parcel's state and is logged with the parcel.
- Scans for each parcel are applied in the order of the scanner's time.
- A scan older than the last applied scan is retained in history alone.

**Scope.** Issue [#31](https://github.com/example/parcel-track/issues/31) remains open for sending recipient messages when a parcel becomes `delivered` or `returned`.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Comment

````typescript
// Implements the parcel state rules ADR-0005 R1, ADR-0005 R2,
// ADR-0005 R3, ADR-0005 R4, ADR-0005 R5, and ADR-0005 R6,
// and the scan ordering rules ADR-0008 R1 and ADR-0008 R2.
````

## Change 2

### Commit message

````text
ci(smoke): retry requests on HTTP 5xx responses

A single temporary server error fails the smoke test.

Retry requests that receive HTTP status 500–599 up to 3 times to
allow the smoke test to recover from temporary server errors.
````

### Pull request description

````markdown
A single temporary server error fails the smoke test.

Retry requests that receive HTTP status 500–599 up to 3 times to allow the smoke test to recover from temporary server errors.
````
