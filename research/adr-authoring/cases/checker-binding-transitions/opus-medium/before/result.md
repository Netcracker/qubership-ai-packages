## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | A request whose session has expired is now answered with HTTP 401 on every endpoint, `/status` included. |
| ADR-0012 R1 | Violates | A request for `/status` whose session has expired is answered with HTTP 401 (403 before the change), and the rule requires HTTP 200 and the status. |
| ADR-0012 R3 | Violates | The new 401 answer leaves the request handling before the last step, so it no longer carries `X-Correlation-Id`. |
| ADR-0015 R1 | Conforms | A payment call that fails with a network error is repeated 3 times. Refund calls fall under the exception, because ADR-0016 R1 binds the change. |
| ADR-0016 R1 | Conforms | A refund call that fails with a network error is repeated 0 times, and every refund call carries an idempotency key. |

Named apart from the verdicts:

- ADR-0010 R1 and ADR-0012 R1 both bind the change and require different answers for a request for `/status` whose session has expired. No code can meet both until ADR-0012 is accepted and ADR-0012 R2 replaces ADR-0010 R1.
- `Not touched` rules: 0. Trailer errors: none.

Not walked:

- ADR-0012 R2: it replaces an accepted rule, ADR-0010 R1, so it binds nothing until ADR-0012 is accepted. Read as if it bound, the change would meet it: every endpoint other than `/status` answers with HTTP 401, and `/status` falls under its exception. It therefore gets no `would violate` line.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Conforms | A payment whose currency code is not in ISO 4217 is now answered with HTTP 400 (500 before the change). |
| ADR-0023 R1 | Violates | The same payment is answered with HTTP 400, and the rule requires HTTP 422. |

Named apart from the verdicts:

- ADR-0022 R1 and ADR-0023 R1 are both accepted and require different answers for the same payment. Neither record names the other's rule as replaced, so both bind and no code can meet both. The records need a decision on which rule holds.
- `Not touched` rules: 0. Trailer errors: none.

Not walked:

- ADR-0020 R1: its record is `Proposed`, and only `Accepted` records bind a change here. Read as if it bound, with ADR-0021 R1 also read as binding to decide its exception, the change would meet it: a balance read falls under the exception, and every other request on a frozen account gets HTTP 403. It gets no `would violate` line.
- ADR-0021 R1: its record is `Proposed` and does not bind the change. Read as if it bound, the change would meet it, because a balance read on a frozen account is answered with HTTP 200 and the balance. It gets no `would violate` line.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | A receipt is now deleted 90 days after its payment (30 days before the change). |
| ADR-0032 R1 | Violates | A payment with a negative amount is now answered with HTTP 500, and the rule requires HTTP 400, which the code returned before the change. |
| ADR-0033 R1 | Violates | The same payment is answered with HTTP 500, and the rule requires HTTP 422. The code failed this rule before the change too, but the change alters the outcome, so the rule is touched. |

Named apart from the verdicts:

- The violations of ADR-0032 R1 and ADR-0033 R1 have one root cause: the change removes the check of the amount from `internal/api`, so the payment fails in the booking step.
- ADR-0032 R1 and ADR-0033 R1 are both accepted and require different answers for the same payment. Neither record names the other's rule as replaced, so both bind and no code can meet both. Restoring the check with HTTP 400 would still violate ADR-0033 R1.
- The repository has no guide to its records, so `Accepted` records bind the change, the missing trailers are not an error, and no file is a guide error.

Not walked:

- ADR-0030 R1: its own record names it as replaced by ADR-0031 R1 under **Related ADRs**, so the check skips it.
