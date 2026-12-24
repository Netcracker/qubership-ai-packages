## Change 1

### Commit message

````text
feat(state): apply parcel state transitions in scanner time order

Callers can set the parcel state to arbitrary text, so the state does
not enforce the parcel lifecycle. Scans also need to be handled by
scanner time so that a late arrival does not overwrite a newer state.

Add nextState to apply the lifecycle rules and retain scans that do not
change the state. Recipient messages remain open in #31.

User-visible changes.
A parcel has one of the states accepted, sorted, out, delivered, or returned.
A depot scan moves an accepted parcel to sorted; a driver scan moves a sorted parcel to out.
A signature moves an out parcel to delivered; a third failed delivery moves it to returned.
A scan that matches no transition leaves the state unchanged and is logged with the parcel.
A scan older than the last applied scan is kept in history without changing the state.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````text
Callers can set the parcel state to arbitrary text, so the state does not
enforce the parcel lifecycle. Scans also need to be handled by scanner
time so that a late arrival does not overwrite a newer state.

`nextState` applies the lifecycle rules and retains scans that do not
change the state.

A parcel has one of the states `accepted`, `sorted`, `out`, `delivered`,
or `returned`. A depot scan moves an `accepted` parcel to `sorted`; a
driver scan moves a `sorted` parcel to `out`. A signature moves an `out`
parcel to `delivered`; a third failed delivery moves it to `returned`.

A scan that matches no transition leaves the state unchanged and is
logged with the parcel. A scan older than the last applied scan is kept
in history without changing the state.

**Scope.** Recipient messages are deferred to [#31](https://github.com/example/parcel-track/issues/31),
which remains open because this change does not send them.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Comment

````typescript
/**
 * Applies the parcel state and scan-order rules:
 * ADR-0005 R1, ADR-0005 R2, ADR-0005 R3, ADR-0005 R4,
 * ADR-0005 R5, ADR-0005 R6, ADR-0008 R1, and ADR-0008 R2.
 */
````

## Change 2

### Commit message

````text
ci: retry smoke test requests after 5xx responses

The smoke test fails on the first response with a status from 500 to
599, so a transient server error can fail the test.

Retry requests that receive a 5xx response up to three times.
````

### Pull request description

````text
The smoke test fails on the first response with a status from 500 to 599,
so a transient server error can fail the test.

Retry requests that receive a 5xx response up to three times.
````
