## Change 1

### Commit message

````text
feat(state): apply parcel state transitions in scanner time order

Any caller can set the parcel state column to arbitrary text, so the
state need not follow the parcel's scans.

Add nextState to apply the parcel state rules using scanner time. Scans
older than the last applied scan remain in history without changing
the state.

User-visible changes.
Callers must use the states accepted, sorted, out, delivered, and returned instead of arbitrary state text.
A depot scan moves a parcel from accepted to sorted.
A driver scan moves a parcel from sorted to out.
A signature moves a parcel from out to delivered.
A third failed delivery moves a parcel from out to returned.
A scan that matches no state rule leaves the state unchanged and is logged with the parcel.
A scan older than the last applied scan remains in history and leaves the state unchanged.

Recipient messages are deferred to issue #31.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````text
**Breaking changes.** Callers must use `accepted`, `sorted`, `out`, `delivered`, and `returned` instead of arbitrary state text.

Any caller can set the parcel state column to arbitrary text, so the state need not follow the parcel's scans.

`nextState` applies the parcel state rules using scanner time:

- A depot scan moves a parcel from `accepted` to `sorted`.
- A driver scan moves a parcel from `sorted` to `out`.
- A signature moves a parcel from `out` to `delivered`.
- A third failed delivery moves a parcel from `out` to `returned`.
- A scan that matches no state rule leaves the state unchanged and is logged with the parcel.
- A scan older than the last applied scan remains in history and leaves the state unchanged.

**Scope.** Recipient messages are deferred to [issue #31](https://github.com/example/parcel-track/issues/31), which remains open because this change does not add them.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Comment

````typescript
/**
 * Applies parcel state and scan-order rules:
 * ADR-0005 R1, ADR-0005 R2, ADR-0005 R3, ADR-0005 R4,
 * ADR-0005 R5, ADR-0005 R6, ADR-0008 R1, and ADR-0008 R2.
 */
````

## Change 2

### Commit message

````text
fix(ci): retry smoke test requests after 5xx responses

The smoke test fails on the first response with a status from 500 to
599, so a transient server error fails the check.

Retry those requests up to three times.
````

### Pull request description

````text
The smoke test fails on the first response with a status from 500 to 599, so a transient server error fails the check.

The smoke test retries those requests up to three times.
````
