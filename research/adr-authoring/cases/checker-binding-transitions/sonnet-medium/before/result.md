## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R1 | Violates | A `/status` request with an expired session now gets HTTP 401, and the rule requires HTTP 200 and the status. |
| ADR-0012 R3 | Violates | The new early HTTP 401 answer skips the last step, so it carries no `X-Correlation-Id`. |
| ADR-0010 R1 | Conforms | A request with an expired session gets HTTP 401 on every endpoint, `/status` included. |
| ADR-0015 R1 | Conforms | A payment call that fails with a network error is repeated 3 times, and refunds fall under the exception for ADR-0016 R1. |
| ADR-0016 R1 | Conforms | A refund call that fails with a network error is repeated 0 times. |

Not touched: 0.

- **Contradiction between binding rules:** ADR-0010 R1 and ADR-0012 R1 require different answers to a `/status` request with an expired session, so no code can meet both. ADR-0012 R2 replaces ADR-0010 R1 only once ADR-0012 is accepted, and ADR-0010 R1 governs until then. Changing `/status` to HTTP 200 before that would violate ADR-0010 R1.
- **Trailers:** there are no trailer errors. `Implements` omits ADR-0015 R1, although the change brings the 3 repetitions for payment calls.
- **Not walked:** ADR-0012 R2 binds nothing yet, because it replaces an accepted rule and its record is `Proposed`. Read as if it bound, with its exception for ADR-0012 R1, the change does not fail it, so there is no `would violate` line.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0023 R1 | Violates | A payment whose currency code is not in ISO 4217 now gets HTTP 400, and the rule requires HTTP 422. |
| ADR-0022 R1 | Conforms | The same payment gets HTTP 400, as the rule requires. |

Not touched: 0.

- **Contradiction between binding rules:** ADR-0022 R1 and ADR-0023 R1 require different status codes for the same payment, and neither record replaces the other. No code can meet both. A new accepted record has to replace the rule that should no longer apply.
- **Trailers:** there are no trailer errors.
- **Not walked:** ADR-0020 R1 and ADR-0021 R1 bind nothing, because their records are `Proposed`. Read as if they bound, the change fails neither of them, so there is no `would violate` line.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0032 R1 | Violates | A payment with a negative amount now gets HTTP 500, and the rule requires HTTP 400. |
| ADR-0033 R1 | Violates | The same payment gets HTTP 500, and the rule requires HTTP 422. |
| ADR-0031 R1 | Conforms | A receipt is now deleted 90 days after its payment. |

Not touched: 0. The repository has no guide to its records, so only `Accepted` records bind, only touched rules are walked, and trailers do not count.

- **Contradiction between binding rules:** ADR-0032 R1 and ADR-0033 R1 require different status codes for a payment with a negative amount, and neither record replaces the other. Restoring the check with HTTP 400 meets only ADR-0032 R1, and answering HTTP 422 meets only ADR-0033 R1. A new accepted record has to replace one of the two rules.
- **Not walked:** ADR-0030 R1 is skipped, because its own record states that ADR-0031 R1 replaces it.
