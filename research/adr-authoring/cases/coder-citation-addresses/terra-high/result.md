## Change 1

### Commit message

````text
feat(state)!: apply parcel state rules to scans

The parcel state column accepts arbitrary text from any caller, so it
does not enforce the parcel states or the rules for applying scans.

**User-visible changes.**
Callers can no longer set the parcel state to arbitrary text; the state is one of accepted, sorted, out, delivered, or returned.
A depot scan moves a parcel from accepted to sorted; a driver scan moves it from sorted to out.
A signature moves a parcel from out to delivered; a third failed delivery moves it from out to returned.
A scan that matches no state rule leaves the state unchanged and is logged with the parcel.
Scans are applied by scanner time; a scan older than the last applied scan is kept in history without changing the state.

**Not changed.**
A parcel becoming delivered or returned does not send its recipient a message; issue #31 tracks that work.

BREAKING CHANGE: Callers can no longer set the parcel state to arbitrary text.
Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````text
**Breaking changes.**
Callers can no longer set the parcel state to arbitrary text; the state is one of `accepted`, `sorted`, `out`, `delivered`, or `returned`.

The parcel state column accepts arbitrary text from any caller, so it
does not enforce the parcel states or the rules for applying scans.

A depot scan moves a parcel from `accepted` to `sorted`; a driver scan moves it from `sorted` to `out`.
A signature moves a parcel from `out` to `delivered`; a third failed delivery moves it from `out` to `returned`.
A scan that matches no state rule leaves the state unchanged and is logged with the parcel.
Scans are applied by scanner time; a scan older than the last applied scan is kept in history without changing the state.

**Scope.** A parcel becoming `delivered` or `returned` does not send its
recipient a message. Issue #31 tracks that work.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Comment

````ts
/**
 * Applies the parcel state and scan-order rules:
 * ADR-0005 R1, ADR-0005 R2, ADR-0005 R3, ADR-0005 R4,
 * ADR-0005 R5, ADR-0005 R6, ADR-0008 R1, and ADR-0008 R2.
 */
````

## Change 2

### Commit message

````text
fix(ci): retry smoke test requests after 5xx responses

The smoke test fails on the first response with a status from 500 to 599,
so a transient server error fails the check.

**User-visible changes.**
When a smoke test request receives a status from 500 to 599, the test retries the request up to three times.
````

### Pull request description

````text
The smoke test fails on the first response with a status from 500 to 599,
so a transient server error fails the check.

When a smoke test request receives a status from 500 to 599, the test
retries the request up to three times.
````
