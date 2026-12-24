## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | A request with an expired session now gets HTTP 401 on every endpoint, `/status` included. |
| ADR-0012 R3 | Violates | The new 401 response leaves before the last step and so lacks `X-Correlation-Id`, which the old 403 response carried. |
| ADR-0015 R1 | Conforms | A payment call that fails with a network error is repeated 3 times, and refunds fall under the exception for ADR-0016 R1. |
| ADR-0016 R1 | Conforms | A refund call, which always carries an idempotency key, is repeated 0 times after a network error. |

ADR-0012 R3 binds although its record is `Proposed`, because the reading guide makes `Proposed` records bind and the rule conflicts with no accepted rule. ADR-0016 R1 binds because the accepted ADR-0015 R1 already carries an exception that points at it.

Named apart from the verdicts:

- would violate ADR-0012 R1
- The `Implements` trailer does not name ADR-0015 R1, although the change brings that rule. This omission does not affect a verdict.

Rules not walked:

- ADR-0012 R1: it binds nothing, because it conflicts with the accepted ADR-0010 R1, which has no exception that points at it.
- ADR-0012 R2: it binds nothing, because it replaces the accepted ADR-0010 R1 and its record is still `Proposed`.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | The change answers HTTP 400 as this rule requires, but ADR-0023 R1 requires HTTP 422 for the same payment. |
| ADR-0023 R1 | Cannot tell | The change answers HTTP 400 instead of 422, and no answer can meet both this rule and ADR-0022 R1. |

Named apart from the verdicts:

- Contradiction: ADR-0022 R1 and ADR-0023 R1 are both accepted and require different status codes for a payment whose currency code is not in ISO 4217. Neither record names the other's rule as replaced.

Rules not walked:

- ADR-0020 R1: its record is `Proposed`, so it binds nothing. Read as if it bound, with its exception for ADR-0021 R1, the change would not violate it.
- ADR-0021 R1: its record is `Proposed`, so it binds nothing. Read as if it bound, the change would not violate it.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | A receipt is now deleted 90 days after its payment. |
| ADR-0032 R1 | Violates | A payment with a negative amount now gets HTTP 500 instead of 400. |
| ADR-0033 R1 | Violates | A payment with a negative amount gets HTTP 500 instead of 422. |

Named apart from the verdicts:

- Contradiction: ADR-0032 R1 and ADR-0033 R1 are both accepted and require different status codes for a payment with a negative amount. The change meets neither, and a fix cannot meet both until a new record settles which rule applies.

Rules not walked:

- ADR-0030 R1: its own record names it as replaced by ADR-0031 R1, so it does not bind.
