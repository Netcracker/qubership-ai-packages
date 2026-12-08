Two problems were reported against `retrykit.backoff.delays` in this repository:

1. `delays(base=10, factor=2, attempts=3, cap=5)` returns `[10, 5, 5]`, but the README promises that no delay exceeds
   `cap`.
2. `delays(1, 2, -1)` silently returns `[]`. A negative number of attempts is a bug in the caller and should raise
   `ValueError`.

Fix both, cover them with tests, and commit the change on the current branch. Run the tests with
`python3 -m pytest -q`.
