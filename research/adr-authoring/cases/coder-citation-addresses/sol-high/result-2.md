## Change 1

### Commit message

````text
feat(state): apply parcel state rules in scanner time order

Any caller can set a parcel's state column to arbitrary text. The
column does not enforce the state model required by ADR-0005 or the
scan ordering required by ADR-0008.

Use `nextState` to determine the parcel's state from its current state
and the incoming scan.

User-visible changes.
Each parcel has exactly one of five states: `accepted`, `sorted`, `out`, `delivered`, or `returned`.
A depot scan moves a parcel from `accepted` to `sorted`.
A driver scan moves a parcel from `sorted` to `out`.
A signature moves a parcel from `out` to `delivered`.
A third failed delivery moves a parcel from `out` to `returned`.
A scan that matches no transition rule is logged with the parcel and preserves its state.
Scans for a parcel are applied in order of the scanner's time.
A scan older than the last applied scan is recorded only in the parcel's history.

Recipient messages for parcels that become `delivered` or `returned`
are deferred to issue #31.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````markdown
Any caller can set a parcel's state column to arbitrary text. ADR-0005 and ADR-0008 require defined state transitions and ordering by the scanner's time.

Each parcel has exactly one of five states: `accepted`, `sorted`, `out`, `delivered`, or `returned`.

- A depot scan moves a parcel from `accepted` to `sorted`.
- A driver scan moves a parcel from `sorted` to `out`.
- A signature moves a parcel from `out` to `delivered`.
- A third failed delivery moves a parcel from `out` to `returned`.
- A scan that matches no transition rule is logged with the parcel and preserves its state.
- Scans for a parcel are applied in order of the scanner's time.
- A scan older than the last applied scan is recorded only in the parcel's history.

**Scope.** Recipient messages for parcels that become `delivered` or `returned` are deferred to [issue #31](https://github.com/example/parcel-track/issues/31).

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Comment

````typescript
// Implements ADR-0005 R1, ADR-0005 R2, ADR-0005 R3, ADR-0005 R4,
// ADR-0005 R5, ADR-0005 R6, ADR-0008 R1, and ADR-0008 R2.
````

## Change 2

### Commit message

````text
ci: retry smoke test requests on HTTP 5xx responses

The smoke test fails on the first HTTP response with a status from
500 to 599.

Retry the request up to three times to allow the smoke test to recover
from transient server errors.
````

### Pull request description

````markdown
The smoke test fails on the first HTTP response with a status from 500 to 599.

Retry requests that receive these responses up to three times to allow the smoke test to recover from transient server errors.
````
