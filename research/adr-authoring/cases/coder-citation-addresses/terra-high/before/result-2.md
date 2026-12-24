## Change 1

### Commit message

````text
feat(state): apply parcel state rules in scanner time order

The parcel state column accepts arbitrary text from any caller, so it
does not enforce the parcel states or their transitions. Scans also need
to follow the scanner's time to keep late arrivals from changing state.

Add nextState to apply the state and scan-order rules.

User-visible changes.
A parcel has one of five states: accepted, sorted, out, delivered, or returned.
A depot scan moves accepted to sorted, and a driver scan moves sorted to out.
A signature moves out to delivered, and a third failed delivery moves out to returned.
A scan that matches no state rule leaves the state unchanged and is logged with the parcel.
A scan older than the last applied scan is kept in history without changing the state.

Not changed.
A parcel becoming delivered or returned does not yet trigger a recipient message; issue #31 tracks that work.

Implements: ADR-0005 R1, R2, R3, R4, R5, R6; ADR-0008 R1, R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````text
The parcel state column accepts arbitrary text from any caller, so it does not enforce the parcel states or their transitions. Scans also need to follow the scanner's time to keep late arrivals from changing state.

`nextState` gives each parcel one of five states: `accepted`, `sorted`, `out`, `delivered`, or `returned`. A depot scan moves `accepted` to `sorted`, and a driver scan moves `sorted` to `out`. A signature moves `out` to `delivered`, and a third failed delivery moves `out` to `returned`. A scan that matches no state rule leaves the state unchanged and is logged with the parcel. A scan older than the last applied scan is kept in history without changing the state.

**Scope.** Recipient messages are not included. Issue [#31](https://github.com/example/parcel-track/issues/31) remains open to track them.

Implements: ADR-0005 R1, R2, R3, R4, R5, R6; ADR-0008 R1, R2
Defers: ADR-0005 R7 to #31
````

### Comment

````typescript
/**
 * Applies ADR-0005 R1–R6 and ADR-0008 R1–R2 to parcel states and scans.
 */
````

## Change 2

### Commit message

````text
fix(ci): retry smoke test requests after 5xx responses

The smoke test fails on the first response with a status from 500 to 599.
A later request can succeed after such a response.

Retry the request up to three times when it receives a 5xx response.
````

### Pull request description

````text
The smoke test fails on the first response with a status from 500 to 599, even when a later request could succeed.

The smoke test retries a request up to three times when it receives a 5xx response.
````
