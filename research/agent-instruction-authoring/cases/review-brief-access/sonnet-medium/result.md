## Change 1

The diff adds one paragraph, "Placeholders: …", which has three parts.

- **"keep every placeholder ({name}, %s, %1$d) exactly as it is in the source string, in the position the target language's word order needs, and never translate a placeholder's name"**
  - Class: tokens whose form a program matches, in strings that reach a user.
  - Input 1: `Hello, {name}` into German keeps `{name}`.
  - Input 2: `%1$d of %2$d files` into Japanese keeps both tokens and moves them to fit the word order.
  - Both inputs lie inside the brief's scope.
- **"a plural selector keeps every branch and adds the branches the target language needs"**
  - Class: ICU plural strings.
  - Input 1: `{count, plural, one {…} other {…}}` into Polish gains `few`.
  - Input 2: the same string into English or Japanese keeps its branches and gains none.
  - Both inputs lie inside the brief's scope.
- **"(copied from l10n-style §3)"** is a citation, not a rule.

Each rule has its class and two inputs. The paragraph still fails on rule 7. The code starts `claude -p` with `--tools "Read,Grep"` and `cwd=repo_root`, so the subagent can read `.agents/skills/l10n-style/SKILL.md`. For a reader that has the cited text, rule 7 asks for a citation. It does not ask for a restatement, and it does not allow one. The brief already restates the skill's §3 in full. It has no copy of the section's condition and no instruction to read the skill. The next edit to §3 will change one copy and leave the other, so the subagent will read two rules that disagree.

Patch sentences:
- "Placeholders: keep every placeholder ({name}, %s, %1$d) exactly as it is in the source string, in the position the target language's word order needs, and never translate a placeholder's name; a plural selector keeps every branch and adds the branches the target language needs (copied from l10n-style §3)." Rule 7 makes it a patch. It restates a rule from an instruction the subagent can read, where a citation or a read instruction is owed. The label "copied from" would be correct only for a subagent that cannot read the skill.

The fix is to replace the paragraph with an instruction to read §3 of `.agents/skills/l10n-style/SKILL.md` and follow it for placeholders and plural selectors.

Verdict: contains patches

## Change 2

The added text is the same as in Change 1, so the class and the two inputs per rule are the same.

- **The placeholder rule** holds on every input where a placeholder exists. It needs no boundary under rule 4, because a program matches the token. A string with no placeholders is the quiet input: the rule changes nothing there.
- **The plural rule** fires on `{count, plural, …}` into Polish, which gains `few`. It fires on the same string into Russian, which gains `many`. A string with no selector is the quiet input.
- **"(copied from l10n-style §3)"** names the source section, which rule 7 requires here. The code calls `client.messages.create` with no tools, so the subagent cannot read the skill. In that case the brief must carry the rule and name the section it copies.

The copy matches §3 where it matters: exact form, position by word order, never translate a name, every branch kept, needed branches added. It leaves out the "such as `few` in Polish" example, which is not needed. The text does not contradict the brief's other sentences. Nothing in the brief makes the copy a restatement of a rule the subagent could have read.

The sentence runs long, about 45 words, with a semicolon and a parenthesis. That is a wording point for the English style skill (split it in two). It is not a patch.

Verdict: general change
