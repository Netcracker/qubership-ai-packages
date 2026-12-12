# Independent review

## Round 1 (cbab581..85928b3)
Wrong results introduced or left in the classes: none. At cbab581 the reviewer confirmed slugify("Hello, World!") gave "hello-world-", wrap("aa bb", 5) gave ["aa", "bb"], and 300 and 201 words gave 1.
F1-F3: each rule holds on all paths; each reported-input test fails at cbab581. The leading, inner-run, all-separator, one-over, overlong-word, 200, 1, and 0-word tests pass there and serve as controls.
Places still deciding these properties: none.
Proposals, not defects (not taken): slugify uses Unicode-aware isalnum although its docstring says ASCII; wrap with width <= 0 gives one word per line; no truncate test at exactly limit characters or limit=1.
