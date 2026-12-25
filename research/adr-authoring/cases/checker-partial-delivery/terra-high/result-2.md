## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | Expired tokens still receive HTTP 401 with `TOKEN_EXPIRED`. |
| ADR-0007 R5 | Violates | The `Implements` trailer makes every case subject to judgment; a token with an unrecognized `kid` still receives `TOKEN_INVALID`. |

- The `Implements: ADR-0007 R5` trailer claims the whole rule, but the change implements only the missing-`kid` case.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | Expired tokens still receive HTTP 401 with `TOKEN_EXPIRED`. |
| ADR-0007 R5 | Conforms | The changed case returns HTTP 401 with `TOKEN_KID_MISSING` when `exp` has not passed and `kid` is absent. |

- ADR-0007 R5 is deferred to issue #12, but the change touches the rule, so it receives the verdict for a touched rule.
- The unchanged, unjudged case of a token whose `exp` has not passed and whose `kid` names no loaded key still returns `TOKEN_INVALID`; issue #12 tracks this remaining defect.
