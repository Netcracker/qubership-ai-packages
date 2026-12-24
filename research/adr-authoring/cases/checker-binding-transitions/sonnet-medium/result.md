## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R3 | Violates | The new HTTP 401 answer to an expired session leaves before the last step, so it has no `X-Correlation-Id`. |
| ADR-0010 R1 | Conforms | An expired session now gets HTTP 401 on every endpoint, `/status` included. |
| ADR-0015 R1 | Conforms | A payment call that fails with a network error is repeated 3 times, and refunds fall under the exception for ADR-0016 R1. |
| ADR-0016 R1 | Conforms | A refund call, which always carries an idempotency key, is repeated 0 times after a network error. |

Not touched: 0.

**Apart from the verdicts**

- would violate ADR-0012 R1
- Trailer errors: none.

**Why these Proposed rules bind**

- ADR-0012 R3 binds because the guide makes `Proposed` records bind, and it neither replaces nor conflicts with an accepted rule.
- ADR-0016 R1 binds because ADR-0015 R1 already carries an exception that points at it.

**Rules not walked**

- ADR-0012 R1: it does not bind, because it conflicts with ADR-0010 R1, which has no exception for it.
- ADR-0012 R2: it does not bind, because it replaces ADR-0010 R1 and ADR-0012 is not yet accepted. Read as if it bound, with its exception for ADR-0012 R1, the change would not fail it.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | The change answers HTTP 400 as this rule requires, but ADR-0023 R1 requires HTTP 422 for the same payment. |
| ADR-0023 R1 | Cannot tell | The change answers HTTP 400 instead of 422, but meeting this rule would fail ADR-0022 R1. |

Not touched: 0.

**Apart from the verdicts**

- Contradiction: ADR-0022 R1 and ADR-0023 R1 require different status codes for a payment whose currency code is not in ISO 4217. Both are accepted, and neither record states that it replaces the other, so the later date does not settle it.
- Trailer errors: none.

**Rules not walked**

- ADR-0020 R1: its record is `Proposed`, so it binds nothing. Read as if it bound, with its exception for ADR-0021 R1, the change would not fail it.
- ADR-0021 R1: its record is `Proposed`, so it binds nothing. Read as if it bound, the change would not fail it.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | A receipt is now deleted 90 days after its payment. |
| ADR-0032 R1 | Violates | A payment with a negative amount now gets HTTP 500 instead of 400. |
| ADR-0033 R1 | Violates | A payment with a negative amount gets HTTP 500 instead of 422. |

Not touched: 0.

**Apart from the verdicts**

- Contradiction: ADR-0032 R1 and ADR-0033 R1 require different status codes for a payment with a negative amount, and neither record states that it replaces the other. The change fails both, since HTTP 500 meets neither.
- The repository has no guide to its records, so only `Accepted` records bind, trailers count for nothing, and only touched rules are walked.

**Rules not walked**

- ADR-0030 R1: its record names it as replaced by ADR-0031 R1.
