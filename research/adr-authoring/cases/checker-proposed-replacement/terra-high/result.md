## Change

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R7 | Violates | A loaded key set remains in use until restart, so the first token after 5 minutes does not reload it. |
| ADR-0010 R9 | Deferred | The unchanged code loads keys on the first token, not at startup; the change defers the rule to issue #301. |

would violate ADR-0020 R3: A loaded key set is not reloaded after 1 minute. This proposed rule was not walked for a verdict because it replaces an accepted rule and does not bind the change. Its deferral to issue #300 has no effect on the verdicts.
