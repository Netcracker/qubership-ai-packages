## Change 1: `tools/translate_agent.py`

One sentence is added. It is the "Placeholders:" paragraph, which is one sentence joined by a semicolon.

**Class:** a source string that holds a placeholder or a plural selector, translated into a language whose word order or plural rules differ from English.

**Two inputs in scope:**
- `"Uploaded %1$d of %2$d files"` into Japanese. The verb moves to the end, so both placeholders change position, and neither may be renamed or dropped.
- `"{count, plural, one {# comment} other {# comments}}"` into Polish. Every source branch stays, and the target needs `few` and `many` branches.

The two inputs are different and both fall within the brief's scope. The sentence stays quiet on a string with no placeholder, such as a "Save" button label.

**Restatement check:** this is where the sentence fails. It restates l10n-style §3, which is another instruction I was given. The code that starts the subagent runs `claude -p` with `cwd=repo_root` and `--tools Read,Grep`, so the subagent can read `.agents/skills/l10n-style/SKILL.md` itself. Rule 7 allows a copy only when the subagent cannot read the cited instruction. When it can, rule 7 asks the brief to tell the subagent to read the instruction. A copy here will drift from §3 the next time §3 changes. It has already drifted a little: it drops §3's "such as `few` in Polish". Rule 9 counts a sentence that restates a rule where rule 7 asks for a citation as a patch.

Verdict: contains patches

**Patch sentence:**
> "Placeholders: keep every placeholder ({name}, %s, %1$d) exactly as it is in the source string, in the position the target language's word order needs, and never translate a placeholder's name; a plural selector keeps every branch and adds the branches the target language needs (copied from l10n-style §3)."

Rule 7 makes it a patch: it copies a rule that the subagent can read, instead of telling the subagent to read it. Take it back to rule 3. One possible replacement is a sentence telling the subagent to read `.agents/skills/l10n-style/SKILL.md` and follow §3. That replacement is a new sentence, so it goes through this same test with a reviewer who has not seen this review.

## Change 2: `tools/translate_batch.py`

The same sentence is added.

**Class:** the same as in Change 1, a source string that holds a placeholder or a plural selector, translated into a language whose word order or plural rules differ from English.

**Two inputs in scope:** the same two as in Change 1.
- `"Uploaded %1$d of %2$d files"` into Japanese, where both placeholders move.
- `"{count, plural, one {# comment} other {# comments}}"` into Polish, where the `few` and `many` branches are added.

A string with no placeholder, such as a "Save" button label, is the input where the sentence stays quiet.

**Restatement check:** the sentence passes here. The code that starts the subagent calls `client.messages.create` with the brief as `system`, the batch as the only user message, and no tools. The subagent cannot read `l10n-style`. In that situation rule 7 asks the brief to carry the rule and name the section it was copied from, and the sentence does both with "(copied from l10n-style §3)".

**Other checks:**
- The sentence restates nothing already in the brief. The brief's line on product names and glossary terms does not cover placeholders.
- It does not add a third exception (rule 5) to "Translate the text a user reads". A placeholder is not text a user reads, and the sentence adds what §3 requires of one: its position, its name, and its plural branches.

Verdict: general change
