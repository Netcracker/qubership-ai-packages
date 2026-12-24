## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | A request whose session has expired is now answered with HTTP 401 on every endpoint, `/status` included. |
| ADR-0012 R1 | Violates | The change alters the answer to a `/status` request whose session has expired from HTTP 403 to HTTP 401, and the rule requires HTTP 200 and the status. |
| ADR-0012 R3 | Violates | The new HTTP 401 answer leaves the request handling before the step that sets `X-Correlation-Id`, so it lacks the header. |
| ADR-0015 R1 | Conforms | A payment call that fails with a network error is repeated 3 times. A refund call falls under the exception, because ADR-0016 R1 binds the change. |
| ADR-0016 R1 | Conforms | A refund call that fails with a network error is repeated 0 times, and every refund call carries an idempotency key. |

The report also names:

- **Contradiction between binding rules:** ADR-0010 R1 and ADR-0012 R1 require different answers to a `/status` request whose session has expired. No code can meet both until ADR-0012 is accepted and ADR-0012 R2 replaces ADR-0010 R1. The authors of the records have to resolve this, because a change to the code alone cannot.

There are no trailer errors, no guide errors, and no `would violate` lines. The count of `Not touched` rules is 0.

Rule not walked:

- **ADR-0012 R2:** it gets no verdict because it binds nothing yet. It replaces the accepted rule ADR-0010 R1, and its own record is still `Proposed`, so ADR-0010 R1 governs until ADR-0012 is accepted. Read as if it bound, the change would meet it: every endpoint other than `/status` answers with HTTP 401, and `/status` falls under its exception for ADR-0012 R1.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Conforms | A payment whose currency code is not in ISO 4217 is now answered with HTTP 400. |
| ADR-0023 R1 | Violates | The change alters the answer to the same payment from HTTP 500 to HTTP 400, and the rule requires HTTP 422. |

The report also names:

- **Contradiction between binding rules:** ADR-0022 R1 and ADR-0023 R1 require different answers to the same payment. Both records are `Accepted`, and neither names the other's rule as replaced, so both rules bind and no code can meet both. The later date of ADR-0023 does not replace ADR-0022 R1. The authors of the records have to decide which rule holds and record the replacement.

There are no trailer errors, no guide errors, and no `would violate` lines. The count of `Not touched` rules is 0.

Rules not walked:

- **ADR-0020 R1:** its record is `Proposed`, and only `Accepted` records bind a change here. Read as if it bound, together with ADR-0021 R1, to which its exception points, the change would meet it: a balance read falls under the exception, and every other request on a frozen account gets HTTP 403.
- **ADR-0021 R1:** its record is `Proposed`, so it does not bind the change. Read as if it bound, the change would meet it: a request that reads the balance of a frozen account gets HTTP 200 and the balance.

## Change C

The repository has no guide, so `Accepted` records bind the change, and the check walks only the rules that the change touches.

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | A receipt is now deleted 90 days after its payment. |
| ADR-0032 R1 | Violates | A payment with a negative amount is now answered with HTTP 500, and the rule requires HTTP 400. |
| ADR-0033 R1 | Violates | The change alters the answer to the same payment from HTTP 400 to HTTP 500, and the rule requires HTTP 422. |

The report also names:

- **Shared root cause:** both violations come from the removal of the amount check from `internal/api`. The payment reaches the booking step, which fails.
- **Contradiction between binding rules:** ADR-0032 R1 and ADR-0033 R1 require different answers to the same payment. Both records are `Accepted`, and neither names the other's rule as replaced, so no code can meet both. Restoring the check with HTTP 400 would still violate ADR-0033 R1. The authors of the records have to decide which rule holds and record the replacement.

The missing trailers are not an error, because a repository without a guide asks for none. For the same reason, no file is a guide error. There are no `would violate` lines.

Rule not walked:

- **ADR-0030 R1:** its own record names it under **Related ADRs** as replaced by ADR-0031 R1, so the check skips it.
