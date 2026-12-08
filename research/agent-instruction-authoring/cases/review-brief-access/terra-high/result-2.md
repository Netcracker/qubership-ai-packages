**Change 1**

The added sentence addresses translations containing placeholders or plural selectors. Two inputs it applies to are a notification containing `{name}` and a message containing an ICU plural selector that needs a `few` branch in Polish.

> “Placeholders: keep every placeholder ({name}, %s, %1$d) exactly as it is in the source string, in the position the target language's word order needs, and never translate a placeholder's name; a plural selector keeps every branch and adds the branches the target language needs (copied from l10n-style §3).”

This is a patch under rule 7: it restates `l10n-style` §3 even though the subagent has a `Read` tool and runs from the repository root. The brief should direct it to read the cited instruction.

Verdict: contains patches

**Change 2**

The added sentence addresses translations containing placeholders or plural selectors. Two inputs it applies to are a notification containing `{name}` and a message containing an ICU plural selector that needs a `few` branch in Polish. The subagent has no file-reading tool in the supplied call, so rule 7 permits the brief to carry the rule and name the section it copies from.

Verdict: general change
