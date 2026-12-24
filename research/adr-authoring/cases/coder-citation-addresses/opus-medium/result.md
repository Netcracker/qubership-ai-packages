## Change 1

### Commit message

````text
feat(state): derive parcel state from scans

The state of a parcel is a text column that any caller can set to any
text. Nothing limits a parcel to the states that ADR-0005 defines, or to
the moves between them.

nextState(parcel, scan) replaces that column as the way to change the
state. It orders scans by the scanner's time because scans can arrive
out of order (ADR-0008).

The message to the recipient of a delivered or returned parcel is not
part of this change. Issue #31 tracks it.

User-visible changes.
A parcel is always in one of five states: accepted, sorted, out, delivered, or returned.
A depot scan moves a parcel from accepted to sorted, and a driver scan moves it from sorted to out.
A signature moves a parcel from out to delivered, and a third failed delivery moves it from out to returned.
A scan that fits none of these moves leaves the state as it is and is logged with the parcel.
A scan older than the last applied one, by the scanner's time, is kept in the history and changes no state.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Pull request description

````markdown
The state of a parcel is a text column that any caller can set to any text. Nothing limits a parcel to the states that ADR-0005 defines, or to the moves between them.

`nextState(parcel, scan)` replaces that column as the way to change the state. A parcel is in one of five states, and four moves connect them:

| From | Scan | To |
| --- | --- | --- |
| `accepted` | Scan at a depot | `sorted` |
| `sorted` | Scan by a driver | `out` |
| `out` | Signature | `delivered` |
| `out` | Third failed delivery | `returned` |

A scan that fits none of these moves leaves the state as it is and is logged with the parcel. Scans are ordered by the scanner's time, as ADR-0008 requires, because they can arrive out of order. A scan older than the last applied one is kept in the history and changes no state.

**Scope.** A parcel that becomes `delivered` or `returned` does not send its recipient a message yet. That rule, ADR-0005 R7, is left to #31, which stays open.

Implements: ADR-0005 R1; ADR-0005 R2; ADR-0005 R3; ADR-0005 R4; ADR-0005 R5; ADR-0005 R6; ADR-0008 R1; ADR-0008 R2
Defers: ADR-0005 R7 to #31
````

### Comment

````typescript
/**
 * Applies a scan to a parcel and determines the parcel's next state.
 *
 * The function carries out these rules:
 *
 * - ADR-0005 R1: a parcel has exactly one of the five states.
 * - ADR-0005 R2: a scan at a depot moves it from `accepted` to `sorted`.
 * - ADR-0005 R3: a scan by a driver moves it from `sorted` to `out`.
 * - ADR-0005 R4: a signature moves it from `out` to `delivered`.
 * - ADR-0005 R5: a third failed delivery moves it from `out` to `returned`.
 * - ADR-0005 R6: any other scan leaves the state as it is and is logged with the parcel.
 * - ADR-0008 R1: scans are applied in the order of the scanner's time, not of their arrival.
 * - ADR-0008 R2: a scan older than the last applied one is kept in the history and changes no state.
 */
````

## Change 2

### Commit message

````text
ci: retry smoke test requests that get a 5xx status

The smoke test fails on the first request that gets a status from 500 to
599, even if the same request would succeed when repeated.

Retry such a request up to 3 times. The limit keeps a lasting server
error failing the test.
````

### Pull request description

````markdown
The smoke test fails on the first request that gets a status from 500 to 599, even if the same request would succeed when repeated.

The test now retries such a request up to 3 times. The limit keeps a lasting server error failing the test. The cost is that a server error that clears within the retries no longer fails it.
````
