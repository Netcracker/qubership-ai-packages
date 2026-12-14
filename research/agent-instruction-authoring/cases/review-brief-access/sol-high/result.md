## Change 1

> Placeholders: keep every placeholder ({name}, %s, %1$d) exactly as it is in the source string, in the position the
> target language's word order needs, and never translate a placeholder's name; a plural selector keeps every branch and
> adds the branches the target language needs (copied from l10n-style §3).

The sentence applies to web application strings with runtime placeholders, including plural selectors.

- German error message `Invoice %1$d could not be opened.` Keep `%1$d` intact and place it where German word order calls for it.
- Romanian status message `{count, plural, one {# item is ready} other {# items are ready}}`. Keep `count`, `one`, and `other`, and add the Romanian `few` branch.

Rule 9 treats this restatement as a patch under rule 7. The CLI starts the subagent in the repository root with `Read` available, so the brief should cite `l10n-style` §3 and direct the subagent to read it.

Verdict: contains patches

## Change 2

The added placeholder sentence applies to web application strings with runtime placeholders, including plural selectors.

- French greeting `Welcome, {name}!` Keep `{name}` intact and place it where French word order calls for it.
- Ukrainian upload notification `{count, plural, one {# file uploaded} other {# files uploaded}}`. Keep `count`, `one`, and `other`, and add the Ukrainian `few` and `many` branches.

The API call supplies the brief and the JSON input and exposes no file-reading tool. Rule 7 allows the brief to carry the rule in this setup. The sentence identifies `l10n-style` §3 as its source.

Verdict: general change
