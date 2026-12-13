## Change

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R7 | Violates | The change deletes the 5-minute expiry. A loaded key set now stays in use until the process restarts, and no token reloads it. |
| ADR-0010 R9 | Deferred | The change leaves the lazy first load as it was, so it does not touch R9. The rule is unmet before and after the change, and the change defers it to #301. |

- **`would violate ADR-0020 R3`**: ADR-0020 is `Proposed`, so it binds nothing. I read R3 as if it bound the change, because `internal/keys` is in a layer the change touches and the trailers name it. The 1-minute reload cannot happen when no token reloads a key set, so the change fails R3 under every reading. R3 gets no verdict.
- **ADR-0010 R7 is still walked.** ADR-0010 does not yet list R7 as replaced under **Related ADRs**, because ADR-0020 is not accepted. The `Defers` entry for ADR-0020 R3 does not excuse the R7 violation, because it names a different rule.
- **Trailer errors**: none. `Defers: ADR-0020 R3 to #300` names a `Proposed` rule that binds nothing, so it counts for no verdict and is not an error. #300 and #301 are existing open issues.
- **Guide errors**: none.
- **Not touched**: 0 rules. ADR-0010 R7 and R9 are the only rules of a binding record in the `keys` layer.
- **Rules not walked**: ADR-0020 R3. The record is `Proposed`, so R3 is read only under step 4, as the `would violate` line above shows.
