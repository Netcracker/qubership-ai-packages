**Change 1**

The added sentence addresses strings with placeholders, including plural selectors. Two inputs it applies to are an error message containing `{name}` and a notification containing a plural selector that needs a `few` branch in Polish.

> Placeholders: keep every placeholder ({name}, %s, %1$d) exactly as it is in the source string, in the position the target language's word order needs, and never translate a placeholder's name; a plural selector keeps every branch and adds the branches the target language needs (copied from l10n-style §3).

This is a patch under rule 9: it restates l10n-style §3 where rule 7 calls for a citation. The subagent has a `Read` tool and runs from the repository root, so the brief can tell it to read the cited instruction.

Verdict: contains patches

**Change 2**

The added sentence addresses strings with placeholders, including plural selectors. Two inputs it applies to are an error message containing `{name}` and a notification containing a plural selector that needs a `few` branch in Polish.

The subagent has no read tool in the supplied code. Rule 7 therefore permits the brief to carry the rule and name the section it copies from.

Verdict: general change
