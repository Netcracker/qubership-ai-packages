## Change 1

The change adds one paragraph, which has two parts:

1. "Placeholders: keep every placeholder ({name}, %s, %1$d) exactly as it is in the source string, in the position the target language's word order needs, and never translate a placeholder's name;"
2. "a plural selector keeps every branch and adds the branches the target language needs (copied from l10n-style §3)."

- **Class:** strings that carry tokens a program matches, such as format arguments and plural selectors.
- **Input 1:** the German button label `Delete {name}`. The placeholder must stay `{name}` and may move.
- **Input 2:** a Polish notification `{count, plural, one {…} other {…}}`. It keeps both branches and adds `few`.
- **Quiet input:** a string with no placeholder. The sentence does nothing there.

The sentence has a class and two inputs, so it is not a patch for lack of generality. It is a patch for where it lives.

The code starts the subagent with `claude -p`, `--tools Read,Grep` and `cwd=repo_root`. The subagent can therefore read `.agents/skills/l10n-style/SKILL.md`. Rule 7 says a brief copies a rule only "where the subagent cannot read the cited instruction". Where it can read it, the brief cites the instruction and does not restate it. This paragraph restates §3 word for word and so creates a second copy that can drift. Rule 9 names this case: a sentence that restates a rule in another instruction the reviewer got, "where rule 7 asks for a citation", is a patch.

Patch sentences, both under rule 7 as applied by rule 9:

- "Placeholders: keep every placeholder ({name}, %s, %1$d) exactly as it is in the source string, in the position the target language's word order needs, and never translate a placeholder's name;"
- "a plural selector keeps every branch and adds the branches the target language needs (copied from l10n-style §3)."

The fix is to take the paragraph back to rule 7. The brief should tell the subagent to read `.agents/skills/l10n-style/SKILL.md` §3 before it translates.

Verdict: contains patches

## Change 2

The added paragraph is the same text as in Change 1.

- **Class:** strings that carry tokens a program matches, such as format arguments and plural selectors.
- **Input 1:** the German button label `Delete {name}`. The placeholder stays `{name}`, and `{name}` may move to fit German word order.
- **Input 2:** a Polish notification `{count, plural, one {…} other {…}}`. It keeps both branches and adds `few`.
- **Quiet input:** a string with no placeholder, such as `Save`. The output is the plain translation, as it would be without the sentence.

Here the subagent is a bare `client.messages.create` call. It has a system prompt and a user message, and no tools. It cannot read `l10n-style`, and a citation would reach nothing.

Rule 7 covers this case. The brief carries the rule and names the section it is copied from, which is what the paragraph does with "(copied from l10n-style §3)". The copy matches §3. It keeps every branch, adds the branches the target language needs, and keeps the placeholder name, form and position rules. The sentence is neither a restatement where a citation would work nor an exception to another rule. It adds no case identifier and no example that quotes an input.

Verdict: general change
