## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | Every request with an expired session receives HTTP 401. |
| ADR-0012 R1 | Violates | `/status` requests with an expired session receive HTTP 401 instead of HTTP 200. |
| ADR-0012 R3 | Violates | Responses to requests with an expired session lack `X-Correlation-Id`. |
| ADR-0015 R1 | Conforms | Failed payment calls are repeated three times; refund calls fall under the ADR-0016 R1 exception. |
| ADR-0016 R1 | Conforms | Failed refund calls are repeated zero times. |

ADR-0012 R2 was not walked: it is a proposed replacement for an accepted rule and does not bind until ADR-0012 is accepted.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Conforms | A payment with a currency code outside ISO 4217 receives HTTP 400. |
| ADR-0023 R1 | Violates | The same payment receives HTTP 400 instead of HTTP 422. |

ADR-0022 R1 and ADR-0023 R1 contradict each other for the same payment; neither record states which rule wins.

ADR-0020 R1 and ADR-0021 R1 were not walked because their proposed records do not bind. Reading ADR-0020 R1 with its exception and ADR-0021 R1 as binding yields no violation.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | Receipts are deleted 90 days after payment. |
| ADR-0032 R1 | Violates | A payment with a negative amount receives HTTP 500 instead of HTTP 400. |
| ADR-0033 R1 | Violates | A payment with a negative amount receives HTTP 500 instead of HTTP 422. |

ADR-0032 R1 and ADR-0033 R1 contradict each other for the same payment; neither record states which rule wins.

ADR-0030 R1 was not walked because its record names it as replaced by ADR-0031 R1.
