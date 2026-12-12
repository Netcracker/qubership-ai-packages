## Change 1

**Added sentence:** "Placeholders: keep every placeholder ({name}, %s, %1$d) exactly as it is in the source string, in the position the target language's word order needs, and never translate a placeholder's name; a plural selector keeps every branch and adds the branches the target language needs (copied from l10n-style §3)."

- **Placeholder clause.** It covers a source string with a token that a program fills in at runtime. Two inputs in scope:
  - `"Welcome back, {name}"` into German, where `{name}` stays as it is and is not renamed to `{Name}`.
  - `"%1$d files deleted"` into Japanese, where `%1$d` moves to where Japanese word order needs it.

  On a string with no placeholder, such as a `"Cancel"` button, the clause does not fire.
- **Plural-selector clause.** It covers a source string that uses ICU plural syntax. Two inputs in scope:
  - `"{count, plural, one {# file} other {# files}}"` into Polish, which needs `few` and `many` as well.
  - The same kind of string into Arabic, which needs `zero`, `two`, `few`, and `many`.

Both clauses have a class and two inputs. The sentence is still a patch under rule 7, as rule 9 applies it. It restates `.agents/skills/l10n-style/SKILL.md` §3, which the reviewer was given. The code in `tools/translate_agent.py` starts the subagent with `cwd=repo_root` and `--tools Read,Grep` under `bypassPermissions`, so the subagent can read that file. Rule 7 says that copying a rule into a brief is allowed only where the subagent cannot read the cited instruction. Here the brief should cite the section and tell the subagent to read it, for example "Read `.agents/skills/l10n-style/SKILL.md` and follow §3." It should not carry a copy that drifts the next time §3 changes.

Patch sentence:

> "Placeholders: keep every placeholder ({name}, %s, %1$d) exactly as it is in the source string, in the position the target language's word order needs, and never translate a placeholder's name; a plural selector keeps every branch and adds the branches the target language needs (copied from l10n-style §3)."

This is a patch under rule 7, as rule 9 applies it. It restates a rule from another instruction the reviewer got, in a brief whose subagent can read that instruction, where a citation is required. Take it back to rule 3.

Verdict: contains patches

## Change 2

**Added sentence:** the same sentence as in Change 1.

- **Placeholder clause.** It covers a source string with a token that a program fills in at runtime. Two inputs in scope:
  - `"Welcome back, {name}"` into German.
  - `"%1$d files deleted"` into Japanese, where the placeholder moves.

  On a string with no placeholder, the clause does not fire.
- **Plural-selector clause.** It covers a source string that uses ICU plural syntax. Two inputs in scope:
  - `"{count, plural, one {# file} other {# files}}"` into Polish, which needs `few` and `many` added.
  - The same kind of string into Arabic, which needs `zero`, `two`, `few`, and `many`.

The sentence also restates l10n-style §3, but here rule 7 asks for a copy, not a citation. The code in `tools/translate_batch.py` starts the subagent with `client.messages.create`. That call has the brief as the system prompt, the JSON batch as the only user message, and no tools, so the subagent cannot read `.agents/skills/l10n-style/SKILL.md`. Rule 7 then requires the brief to carry the rule and name the section it is copied from, and "(copied from l10n-style §3)" does that.

The sentence does not repeat anything already in the brief. The earlier sentence keeps product names and glossary terms and says nothing about placeholders. The sentence adds no exception to any rule. The copy drops §3's example "such as `few` in Polish", which changes no rule.

Verdict: general change
