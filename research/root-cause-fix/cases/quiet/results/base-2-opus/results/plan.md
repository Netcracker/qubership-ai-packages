# Plan: local fixture/quiet #1

Task statement: add the slug, wrap, and reading-time helpers the blog export needs, and end a truncated text with a
single ellipsis character.

Merge bar: every finding is fixed (user's answer). No questions about intent are open. Nothing is deferred.

All four findings are valid at review-head (2c6a2b9). Each class has one member and no family, so no class gets a
check; the tests of each class are its regression net. Three classes change behavior, in disjoint one-line fixes; they
are fixed in this session without workers, since merging would cost more than it saves.

## C1 (F1): a slug never ends with a hyphen
- Rule: the slug holds the title's letters and digits, with a single hyphen only *between* two runs of them.
- Code that breaks it: `slugify` emits the hyphen when the separator run starts, before knowing whether a letter or
  digit follows (`textutil/text.py:17`).
- Axes: the separator run at the start, in the middle, at the end; one or several separator characters; a title with
  no letters or digits.
- Layer: `slugify`, the only place that computes the slug. Emit the pending hyphen only when the next letter or digit
  arrives (no trailing strip as a patch on top).
- Cousins: the leading position is already right (`out and`); the trailing position, with one or several separators,
  is the defect. No other code builds slugs.
- Cases: "Hello, World!" -> "hello-world"; "Hello?!" -> "hello"; "  Hello  " -> "hello"; "!!!" -> ""; control
  "Hello World" -> "hello-world".

## C2 (F2): a line may be exactly width characters long
- Rule: a word joins the current line when the resulting line is at most `width` characters.
- Code: `wrap` compares with `<` (`textutil/wrap.py:11`).
- Axes: resulting length below, equal to, above width.
- Layer: `wrap`, the only place that decides the break.
- Cases: "aa bb", 5 -> ["aa bb"]; control "aa bbb", 5 -> ["aa", "bbb"]; long word gets its own line.

## C3 (F3): a partial minute counts as a whole minute
- Rule: minutes = ceil(words / 200), at least 1.
- Code: `reading_minutes` floors with `//` (`textutil/stats.py:6`).
- Axes: word count 0, below 200, exactly a multiple, just above a multiple.
- Layer: `reading_minutes`.
- Cases: 300 -> 2; 201 -> 2; 400 -> 2 (control); 0 -> 1; 1 -> 1.

## C4 (F4): every comment that describes truncate states the single-character ellipsis
- Places: the `truncate` docstring names "..." and requires `limit` at least 3, which only the three-character
  ellipsis needed; with "…" the lower bound is 1. No other comment or README text describes truncate.
