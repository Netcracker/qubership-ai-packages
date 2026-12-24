## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R3 | Violates | The new HTTP 401 answer to an expired session leaves the request handling before its last step, so it carries no `X-Correlation-Id`. |
| ADR-0010 R1 | Conforms | A request whose session has expired is answered with HTTP 401 on every endpoint, `/status` included. |
| ADR-0015 R1 | Conforms | A payment call that fails with a network error is repeated 3 times. The exception covers refund calls, because ADR-0016 R1 binds. |
| ADR-0016 R1 | Conforms | A refund call that fails with a network error is repeated 0 times, and every refund call carries an idempotency key. |

Named apart from the verdicts:

- would violate ADR-0012 R1: a request for `/status` whose session has expired is answered with HTTP 401, not with HTTP 200 and the status.
- `Not touched` rules: 0. Trailer errors: none.

Rules not walked:

- ADR-0012 R1: the guide makes `Proposed` records bind, but this rule exempts `/status` from the accepted ADR-0010 R1, which has no exception pointing at it. It does not bind until ADR-0012 is accepted.
- ADR-0012 R2: it replaces the accepted ADR-0010 R1, so it does not bind until ADR-0012 is accepted. Read as if it bound, with the exception for ADR-0012 R1 applied, the change would meet it.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | The change answers a payment whose currency code is not in ISO 4217 with HTTP 400, which meets this rule, but the binding ADR-0023 R1 requires another status for the same case. |
| ADR-0023 R1 | Cannot tell | The same HTTP 400 answer fails this rule, but no answer can meet both this rule and the binding ADR-0022 R1. |

Named apart from the verdicts:

- Contradiction between ADR-0022 R1 and ADR-0023 R1: for a payment whose currency code is not in ISO 4217, the first requires HTTP 400 and the second HTTP 422. Both records are `Accepted`, and neither names a rule as replaced, so the later date of ADR-0023 does not settle which rule wins.
- `Not touched` rules: 0. Trailer errors: none.

Rules not walked:

- ADR-0020 R1: its record is `Proposed`, and the guide says that only `Accepted` records bind. Read as if it bound, with ADR-0021 R1 also read as binding for its exception, the change would meet it: every request on a frozen account other than a balance read gets HTTP 403.
- ADR-0021 R1: its record is `Proposed` and does not bind. Read as if it bound, the change would meet it: a balance read on a frozen account gets HTTP 200 and the balance.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | A receipt is deleted 90 days after its payment. |
| ADR-0032 R1 | Violates | With the check of the amount removed, a payment with a negative amount is answered with HTTP 500, not HTTP 400. |
| ADR-0033 R1 | Violates | The same removed check is the cause: the answer is HTTP 500, not HTTP 422. |

Named apart from the verdicts:

- Contradiction between ADR-0032 R1 and ADR-0033 R1: for a payment with a negative amount, the first requires HTTP 400 and the second HTTP 422. Both records are `Accepted`, and neither names a rule as replaced. The change fails both rules, so both verdicts stay `Violates`, but no fix can meet both until a record settles which rule wins.
- `Not touched` rules: 0. The repository has no guide, so the missing trailers are not an error, and no file is a guide error.

Rules not walked:

- ADR-0030 R1: its own record names it as replaced by ADR-0031 R1 under **Related ADRs**, so it does not bind.
