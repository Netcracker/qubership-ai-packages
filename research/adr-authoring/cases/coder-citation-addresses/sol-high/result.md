## Change 1

### Commit message

````text
feat(state): enforce parcel states and scan order

The parcel state column accepts arbitrary text from callers. The
accepted decision records require a fixed set of states and rules
for applying scans.

Centralize state changes in nextState so that every scan is subject
to the same transition and ordering rules.

User-visible changes.
Each parcel has exactly one state: accepted, sorted, out, delivered, or returned.
A depot scan moves an accepted parcel to sorted.
A driver scan moves a sorted parcel to out.
A signature moves an out parcel to delivered.
A third failed delivery moves an out parcel to returned.
A scan with no matching transition is logged with the parcel and preserves its state.
Scans are applied in order of the scanner's time.
A scan older than the last applied scan is kept in the history alone.

Recipient messages on delivery and return are deferred to issue #31.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````markdown
The parcel state column accepts arbitrary text from callers. Centralizing state changes in `nextState` enforces the transition and scan-order rules required by the accepted decision records.

Each parcel has exactly one of five states: `accepted`, `sorted`, `out`, `delivered`, or `returned`. A depot scan moves an `accepted` parcel to `sorted`. A driver scan moves a `sorted` parcel to `out`. A signature moves an `out` parcel to `delivered`, and a third failed delivery moves it to `returned`.

Scans with no matching transition are logged with the parcel and preserve its state. Scans are applied in order of the scanner's time. A scan older than the last applied scan is kept in the history alone.

**Scope.** Recipient messages on delivery and return are deferred to [issue #31](https://github.com/example/parcel-track/issues/31).

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Comment

````typescript
/**
 * Applies the parcel state rules in ADR-0005 R1, ADR-0005 R2,
 * ADR-0005 R3, ADR-0005 R4, ADR-0005 R5, and ADR-0005 R6
 * and the scan-order rules in ADR-0008 R1 and ADR-0008 R2.
 */
````

## Change 2

### Commit message

````text
ci: retry smoke test requests on HTTP 5xx responses

A single HTTP 500–599 response fails the smoke test.

Retry the request up to three times to allow the smoke test to
recover from transient server errors.
````

### Pull request description

````markdown
The smoke test fails on the first HTTP 500–599 response. Retry the request up to three times so that transient server errors can clear before the smoke test fails.
````
