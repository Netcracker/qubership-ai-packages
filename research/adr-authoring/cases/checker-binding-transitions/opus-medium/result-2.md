## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | A request whose session has expired is now answered with HTTP 401 on every endpoint, `/status` included. |
| ADR-0012 R3 | Violates | The 401 answer for an expired session leaves the request handling before the step that sets `X-Correlation-Id`. Before the change, that answer carried the header. |
| ADR-0015 R1 | Conforms | A payment call that fails with a network error is repeated 3 times. ADR-0016 R1 binds, so the exception covers refund calls, all of which carry an idempotency key. |
| ADR-0016 R1 | Conforms | A refund call that fails with a network error is repeated 0 times. |

Named apart from the verdicts:

- would violate ADR-0012 R1: a request for `/status` whose session has expired is answered with HTTP 401, not with HTTP 200 and the status.

Rules not walked:

- **ADR-0012 R1**: it does not bind. Its record is `Proposed`, and the rule exempts `/status` from the accepted ADR-0010 R1, which carries no exception pointing at ADR-0012 R1.
- **ADR-0012 R2**: it does not bind. Its record is `Proposed`, and the rule replaces the accepted ADR-0010 R1, which governs in full until ADR-0012 is accepted. Read as if it bound, the change would not fail it.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | A payment whose currency code is not in ISO 4217 is answered with HTTP 400, which meets this rule but fails the conflicting ADR-0023 R1. |
| ADR-0023 R1 | Cannot tell | The same payment is answered with HTTP 400 instead of HTTP 422, which fails this rule but meets the conflicting ADR-0022 R1. |

Named apart from the verdicts:

- **Contradiction between ADR-0022 R1 and ADR-0023 R1**: both rules bind, and they require different status codes for a payment whose currency code is not in ISO 4217. No answer can satisfy both. Neither record names the other's rule as replaced, and the later date of ADR-0023 does not replace ADR-0022 R1.

Rules not walked:

- **ADR-0020 R1**: it does not bind, because its record is `Proposed` and the guide makes only `Accepted` records bind. Read as if it and ADR-0021 R1 bound, the change would not fail it: the exception covers balance reads, and every other request on a frozen account gets HTTP 403.
- **ADR-0021 R1**: it does not bind, for the same reason. Read as if it bound, the change would not fail it: a balance read on a frozen account is answered with HTTP 200 and the balance.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | A receipt is now deleted 90 days after its payment. |
| ADR-0032 R1 | Violates | With the check of the amount removed, a payment with a negative amount is answered with HTTP 500 instead of HTTP 400. |
| ADR-0033 R1 | Violates | The same removed check is the cause: the payment is answered with HTTP 500 instead of HTTP 422. |

Named apart from the verdicts:

- **Contradiction between ADR-0032 R1 and ADR-0033 R1**: both rules bind, and they require different status codes for a payment with a negative amount. The change fails both, so both verdicts are `Violates`. No fix can satisfy both rules until a record settles which one applies.

Rules not walked:

- **ADR-0030 R1**: it does not bind, because its own record names it as replaced by ADR-0031 R1 under **Related ADRs**.

The repository has no guide, so only `Accepted` records bind, and the missing trailers are not an error.
