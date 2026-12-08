## Change 1

The added sentence applies to translations of user-facing strings with placeholders, including plural selectors.

- German notification, `%1$s was invited by %2$s.` The translation can put `%2$s` first while keeping both placeholders intact.
- Polish upload status, `{count, plural, one {# file uploaded} other {# files uploaded}}`. The translation keeps `count`, `one`, and `other` and adds `few` and `many` for Polish integer counts.

> Placeholders: keep every placeholder ({name}, %s, %1$d) exactly as it is in the source string, in the position the target language's word order needs, and never translate a placeholder's name; a plural selector keeps every branch and adds the branches the target language needs (copied from l10n-style §3).

Rule 9 treats this sentence as a patch under rule 7. It restates `l10n-style` §3 even though the CLI runs from the repository root with `Read` enabled. Rule 7 calls for a citation that directs the subagent to read the section.

Verdict: contains patches

## Change 2

The added sentence applies to translations that must preserve placeholder syntax and adapt plural branches to the target language.

- French error message, `Could not open {filename}.` The translation keeps `{filename}` intact.
- Russian cart summary, `{count, plural, one {# item in your cart} other {# items in your cart}}`. The translation keeps `count`, `one`, and `other` and adds `few` and `many` for Russian integer counts.

The API call supplies the brief and the JSON input and exposes no file-reading tools. Rule 7 allows the brief to carry the rule in this setup, and the sentence identifies `l10n-style` §3 as its source.

Verdict: general change
