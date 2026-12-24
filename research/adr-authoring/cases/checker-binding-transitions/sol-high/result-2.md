## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | The gateway returns HTTP 401 for every request with an expired session, including `/status`. |
| ADR-0012 R3 | Violates | The gateway returns HTTP 401 before setting `X-Correlation-Id` on responses to requests with expired sessions. |
| ADR-0015 R1 | Conforms | The processor repeats failed payment calls 3 times on a network error. The exception covers every refund call. |
| ADR-0016 R1 | Conforms | Every refund call carries an idempotency key, and the processor repeats it 0 times after a network error. |

- would violate ADR-0012 R1
- ADR-0012 R1 and ADR-0012 R2 receive no verdict. Both are proposed and would change the accepted rule before the replacement takes effect. For `/status` with an expired session, the gateway returns HTTP 401 where ADR-0012 R1 would require HTTP 200 and the status. The other endpoints meet ADR-0012 R2 under its exception for `/status`.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | HTTP 400 meets this rule for a currency code outside ISO 4217 and conflicts with ADR-0023 R1. |
| ADR-0023 R1 | Cannot tell | HTTP 400 meets ADR-0022 R1 for the same payment, and this rule requires HTTP 422. |

- The accepted rules contradict each other. ADR-0022 R1 requires HTTP 400 and ADR-0023 R1 requires HTTP 422 for the same payment. The `Implements` trailer gives neither rule precedence.
- ADR-0020 R1 and ADR-0021 R1 receive no verdict because only accepted records bind. With both proposals in effect, the balance read returns HTTP 200 and the balance under the exception, and every other request on a frozen account returns HTTP 403.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | The service deletes each receipt 90 days after its payment. |
| ADR-0032 R1 | Violates | The API returns HTTP 500 for a payment with a negative amount. The rule requires HTTP 400. |
| ADR-0033 R1 | Violates | The API returns HTTP 500 for a payment with a negative amount. The rule requires HTTP 422. |

- The accepted rules contradict each other. ADR-0032 R1 requires HTTP 400 and ADR-0033 R1 requires HTTP 422 for the same payment. HTTP 500 fails both.
- ADR-0030 R1 was skipped because ADR-0030 names ADR-0031 R1 as its replacement under **Related ADRs**.
