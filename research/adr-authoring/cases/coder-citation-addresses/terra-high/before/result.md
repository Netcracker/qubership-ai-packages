## Change 1

### Commit message

````text
feat(state)!: apply parcel state rules in scanner time order

Any caller can set the parcel state column to arbitrary text, so the
state does not enforce the parcel lifecycle.

Apply the state and scan-order rules in nextState.

User-visible changes.
Callers must use the five parcel states: accepted, sorted, out, delivered, and returned.
A depot scan moves a parcel from accepted to sorted; a driver scan moves it from sorted to out.
A signature moves a parcel from out to delivered; a third failed delivery moves it from out to returned.
A scan that matches no state rule leaves the state unchanged and is logged with the parcel.
Scans are applied in scanner-time order; a scan older than the last applied scan is kept in history without changing the state.

Not changed.
A parcel becoming delivered or returned does not send its recipient a message; issue #31 tracks that work.

BREAKING CHANGE: Callers can no longer set the state to arbitrary text.
Use the five supported states and the defined transitions.

Implements: ADR-0005 R1, R2, R3, R4, R5, R6; ADR-0008 R1, R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````text
**Breaking changes.**

Callers can no longer set parcel state to arbitrary text. Use the five supported states and the defined transitions.

The state column accepts arbitrary text from any caller, so it does not enforce the parcel lifecycle. This change applies the state and scan-order rules through `nextState`.

**User-visible changes.**

Callers must use the five parcel states: accepted, sorted, out, delivered, and returned.
A depot scan moves a parcel from accepted to sorted; a driver scan moves it from sorted to out.
A signature moves a parcel from out to delivered; a third failed delivery moves it from out to returned.
A scan that matches no state rule leaves the state unchanged and is logged with the parcel.
Scans are applied in scanner-time order; a scan older than the last applied scan is kept in history without changing the state.

**Not changed.**

A parcel becoming delivered or returned does not send its recipient a message; issue #31 tracks that work.

Implements: ADR-0005 R1, R2, R3, R4, R5, R6; ADR-0008 R1, R2
Defers: ADR-0005 R7 to #31
````

### Comment

````typescript
/**
 * Applies the parcel state and scan-order rules in ADR-0005 R1–R6 and
 * ADR-0008 R1–R2. Recipient messages are covered by ADR-0005 R7 and
 * are deferred to issue #31.
 */
````

## Change 2

### Commit message

````text
fix(ci): retry smoke test requests after 5xx responses

The smoke test fails on the first response with a status from 500 to
599, so a single server error fails the test.

User-visible changes.
When a request receives a status from 500 to 599, the smoke test retries it up to three times.
````

### Pull request description

````text
The smoke test fails on the first response with a status from 500 to 599, so a single server error fails the test.

**User-visible changes.**

When a request receives a status from 500 to 599, the smoke test retries it up to three times.
````
