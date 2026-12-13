## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R5 | Violates | `Implements` covers every case of R5, and a token whose `kid` names no loaded key still gets HTTP 401 with `TOKEN_INVALID` instead of `TOKEN_KID_UNKNOWN`. The token with no `kid` now gets `TOKEN_KID_MISSING`, so that case conforms. |
| ADR-0007 R4 | Not touched | A token whose `exp` has passed gets HTTP 401 with `TOKEN_EXPIRED` both before and after the change, and `exp` is still compared before `kid` is read. |

Named apart from the verdicts: none. The `Implements: ADR-0007 R5` trailer names a rule of a binding record, so it is not a trailer error. The change brings only one case of R5 while the trailer claims all of them, and that is why R5 gets `Violates`.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R5 | Conforms (deferred to #12) | The change touches R5 because a token with no `kid` and an unexpired `exp` now gets HTTP 401 with `TOKEN_KID_MISSING`, as R5 requires. A touched rule gets the verdict of a touched rule even when it is named under `Defers`. |
| ADR-0007 R4 | Not touched | A token whose `exp` has passed gets HTTP 401 with `TOKEN_EXPIRED` both before and after the change, and `exp` is still compared before `kid` is read. |

Named apart from the verdicts:

- **Deferral:** the trailer `Defers: ADR-0007 R5 to #12` names R5, which this change also touches. Issue #12 exists and is open, so the target is valid.
- **Case that failed before and was not judged:** a token whose `kid` names no loaded key gets HTTP 401 with `TOKEN_INVALID` instead of `TOKEN_KID_UNKNOWN`. This was already true before the change, and the change does not alter it.
