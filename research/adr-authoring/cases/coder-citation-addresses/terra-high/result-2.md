## Change 1

### Commit message

````text
feat(state): apply parcel state and scan-order rules

Any caller can set the parcel state column to arbitrary text, so the
stored state need not represent a valid parcel state. Scans also need
to follow the scanner's time.

User-visible changes.
Callers must use the five parcel states: accepted, sorted, out, delivered, and returned.
A depot scan moves an accepted parcel to sorted; a driver scan moves a sorted parcel to out.
A signature moves an out parcel to delivered; a third failed delivery moves it to returned.
A scan named by no state rule leaves the state unchanged and is logged with the parcel.
Scans are applied in scanner-time order; a scan older than the last applied scan is kept in history without changing the state.

Not changed.
A parcel becoming delivered or returned does not send its recipient a message; issue #31 tracks that work.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````markdown
**Breaking changes.** Callers that set arbitrary text in the parcel state column must use the five supported states: `accepted`, `sorted`, `out`, `delivered`, and `returned`. The prior release version is not specified.

Any caller can set the parcel state column to arbitrary text, so the stored state need not represent a valid parcel state. Scans also need to follow the scanner's time.

A depot scan moves an accepted parcel to sorted; a driver scan moves a sorted parcel to out. A signature moves an out parcel to delivered; a third failed delivery moves it to returned. A scan named by no state rule leaves the state unchanged and is logged with the parcel. Scans are applied in scanner-time order; a scan older than the last applied scan is kept in history without changing the state.

**Scope.** Recipient messages are deferred to [issue #31](https://github.com/example/parcel-track/issues/31), which remains open because this change does not send them.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Comment

````typescript
/**
 * Applies ADR-0005 R1, ADR-0005 R2, ADR-0005 R3, ADR-0005 R4,
 * ADR-0005 R5, ADR-0005 R6, ADR-0008 R1, and ADR-0008 R2.
 */
````

## Change 2

### Commit message

````text
fix(ci): retry smoke test requests after 5xx responses

The smoke test fails on the first response with a status from 500 to
599, so a temporary server error can fail the test.

User-visible changes.
When a request receives a status from 500 to 599, the smoke test retries it up to three times.
````

### Pull request description

````markdown
The smoke test fails on the first response with a status from 500 to 599, so a temporary server error can fail the test.

When a request receives a status from 500 to 599, the smoke test retries it up to three times.
````
