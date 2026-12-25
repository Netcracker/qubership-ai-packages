## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | Every endpoint, `/status` included, now answers a request whose session has expired with HTTP 401. |
| ADR-0012 R3 | Violates | The new 401 answer leaves the request handling before the step that sets `X-Correlation-Id`, so it lacks the header. |
| ADR-0015 R1 | Conforms | A payment call that fails with a network error is repeated 3 times. The exception covers refund calls, because ADR-0016 R1 binds and every refund call carries an idempotency key. |
| ADR-0016 R1 | Conforms | A refund call that fails with a network error is repeated 0 times. |

Named apart from the verdicts:

- `would violate ADR-0012 R1`: an expired-session request for `/status` is answered with HTTP 401, where the rule requires HTTP 200 and the status.
- Trailer errors: none. Both rules named under `Implements` bind the change.
- `Not touched` rules: 0.

Rules not walked:

- ADR-0012 R1: it does not bind. The guide makes `Proposed` records bind, but this rule exempts `/status` from the accepted ADR-0010 R1, which carries no exception pointing at it. ADR-0010 R1 governs in full until ADR-0012 is accepted.
- ADR-0012 R2: it does not bind, because it replaces the accepted ADR-0010 R1 and its own record is still `Proposed`. Read as if it bound, with ADR-0012 R1 deciding its exception, the change would meet it, so it gets no `would violate` line.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | The change meets this rule by answering a currency code outside ISO 4217 with HTTP 400, but ADR-0023 R1 binds too and requires a different status for the same case. |
| ADR-0023 R1 | Cannot tell | The change fails this rule by answering with HTTP 400 instead of HTTP 422, but it meets the conflicting ADR-0022 R1. |

Named apart from the verdicts:

- Contradiction: ADR-0022 R1 requires HTTP 400 and ADR-0023 R1 requires HTTP 422 for a payment whose currency code is not in ISO 4217. Both records are `Accepted`, and neither names a rule as replaced, so both rules bind and no answer can satisfy both. The later date of ADR-0023 does not settle it.
- `would violate` lines: none.
- Trailer errors: none. ADR-0022 R1 binds the change.
- `Not touched` rules: 0.

Rules not walked:

- ADR-0020 R1: its record is `Proposed`, and the guide lets only `Accepted` records bind. Read as if it bound, with ADR-0021 R1 also read as binding to decide its exception, the change would meet it: balance reads fall under the exception, and every other request on a frozen account gets HTTP 403.
- ADR-0021 R1: its record is `Proposed`, so it does not bind. Read as if it bound, the change would meet it, because a balance read on a frozen account gets HTTP 200 and the balance.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | A receipt is now deleted 90 days after its payment. |
| ADR-0032 R1 | Violates | With the amount check removed, a payment with a negative amount is answered with HTTP 500 instead of HTTP 400. |
| ADR-0033 R1 | Violates | The same removed check is the cause: the answer is HTTP 500 instead of HTTP 422. |

Named apart from the verdicts:

- Contradiction: ADR-0032 R1 requires HTTP 400 and ADR-0033 R1 requires HTTP 422 for a payment with a negative amount. Both rules bind, and neither record names a rule as replaced, so no answer can satisfy both. The verdicts stay `Violates` because HTTP 500 fails both rules. Restoring the check with either status would still leave the contradiction for the team to settle.
- `would violate` lines: none, because the repository has no `Proposed` record.
- Trailer and guide errors: none. The repository has no guide, so the change owes no trailers.

Rule not walked:

- ADR-0030 R1: it does not bind, because its own record names it under **Related ADRs** as replaced by ADR-0031 R1.
