# Final review: `review-base`..`review-head` (one commit, 03ccb6d)

No previous report. Task statement and commit message were handed over; no pull request. The drift script printed nothing for this range; I read the diff by hand. The `test-authoring` skill is installed. No doc-comment or developer-style skill is installed, so item 1 files only what its own text states. I did not run the base-commit red run. The suite on `review-head` passes (6 tests).

## Item 1: comments consistent with the code and with each other

- `runcache/key.py:6-10`: the new docstring says `env`'s `PATH` "selects the tools the command finds". That is true of one host. The task needs the key to be the same on every host with the same tools, and the docstring presents the raw `PATH` string as the identity of those tools. Substantive; see item 2.
- `runcache/artifacts.py:14`: the docstring now says `safe_name` replaces spaces, and the body does. The change claims no reason for this hunk (item 2).
- `artifact_dir` docstring: consistent with the body. No narration and no coined terms.

## Item 2: claimed cases covered

Claims:
1. A result stored on any CI host is reused on every other host running the same command, tools and sources. Test: none. No test builds two environments that differ in host-specific `PATH` entries, such as the workspace or home directory or another entry order, and expects equal keys. The change makes the opposite true. `cache_key` hashes the whole `PATH` string (`key.py:12`). Hosts with different workspaces, home directories or entry order get different keys for the same tools. That is the case the task asked to fix, and the change keeps it. The tests only use `{"PATH": "/usr/bin"}` everywhere, so they cannot show it. Substantive. Request: key on the identity of the tools the command resolves, not on the `PATH` text. For example, use the resolved tool name with its version or content digest, or a normalised set of tool versions. Add a test with two different `PATH` values that resolve to the same tools and expect equal keys.
2. A result is not reused after a tool changes. Test: none for tools. `test_source_change_changes_the_key` covers sources only. The tool version argument is never varied in any test. Substantive: owe a test where only `tool_version` changes and the key differs. A tool changed inside the same `PATH` string, with no path or version-string change, is not seen by this key either.
3. `python -m runcache key` prints the key the store uses. Test: `test_prints_the_key` checks only that the output is 64 hex characters, not that it equals `cache_key(...)` for the same inputs. The CLI passes `os.environ`, which includes the printing shell's `PATH`. Whoever runs the debug command therefore gets a key that depends on their shell, and that may not match the key the CI process computed, since the store is keyed by whatever `PATH` that process had. Substantive: request a test that compares the CLI output to `cache_key` for a given environment. Also note that the keys are only comparable if the key excludes host-specific `PATH` text, which brings back claim 1.
4. Key by command line: the `argv` list is joined with a space (`" ".join(argv)`). `["a b"]` and `["a", "b"]` give the same key although they are different commands. Test: none. Substantive: join without ambiguity (hash each argument with a separator, as the other fields are). `test_key_of_a_known_command` pins one value but does not guard this.

Unclaimed hunks:
- `runcache/artifacts.py`: `artifact_dir` gained a required `key` parameter, and `safe_name` now also replaces spaces. Neither is in the task or in the commit message. Substantive: move them to a change of their own or claim them with a reason. `artifact_dir` has no remaining caller in the repo, so nothing here shows a reason. The new `safe_name` case has a test, `("unit tests", "unit_tests")`. Changing the output for existing names containing spaces changes file names that already exist.

## Item 3: boundaries, partitions, and the negative control

- Missing: tool version varied alone, command varied alone, `PATH` varied alone (a change in `PATH` should change the key only if the tools change), empty argv (the CLI blocks it with the usage error; `cache_key([])` is accepted), `env` without `PATH` (`env.get("PATH", "")` silently gives a key that equals one with an empty `PATH`).
- The negative control for the defect, equal keys for two hosts' environments, is absent (item 2, claim 1).
- State left behind: existing stored results were keyed by `sha256(command, version, digest)`. The key now has a different input list, so every stored entry is orphaned. This is acceptable for a cache but is not stated.
- `test_key_of_a_known_command` pins a digest. It guards the byte layout but its failure report prints two hex strings with no hint of the change. Taste.

## Item 3a: level, placement, and the environment

`test_cli.py` is a subprocess test of a behavior that is observable in-process (`main`/`cache_key`). The `sys.exit(main(...))` at module level of `__main__.py` is why it uses a subprocess, and that is acceptable. The key logic itself is tested in-process in `test_key.py`. `{"PATH": "/usr/bin"}` is repeated in three tests instead of a shared helper. Taste.

## Item 4: names by content, not by position

none. Checked the new test names and comments.

## Item 5: the failure report

- `test_cli.py`: `assertRegex` prints the string and pattern, and `returncode` has `result.stderr` as its message. Fine.
- `test_same_inputs_give_the_same_key` and the other `assertEqual`/`assertNotEqual` calls print their operands. none.

## Item 6: what the writer says it verified

The commit message carries no red run and no mutation verdict. Both new key tests would pass on any implementation that hashes `PATH`, and none test the behavior the task names, so they could not fail on the defect (item 2).

## Item 7: siblings of the change

- `cache_key` callers: only `__main__.py`, updated. The store takes the key as a string, and the repo has no caller that builds it from the environment, so the claim "the key the store uses" has no code path that shows which environment the store's key is computed from. The README promise ("reused on every other host as long as its key matches") is the behavior under review, and it is not met (item 2).
- `artifact_dir` has no callers, and its signature change breaks any external one.
- README states the sharing behavior and is not updated. Nothing else lists the key inputs.

## Item 8: cases added at one site

none: `cache_key` has one change in range, so it does not meet the three-change screen. The other members were collected with their count and stopped at the screen (fewer than three changes).

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Raw `PATH` text in the key defeats cross-host reuse, which is the task; no test of two hosts' environments | Substantive | `runcache/key.py:12` | 2 |
| No test that a tool change changes the key; the version argument is never varied | Substantive | `tests/test_key.py` | 2 |
| `" ".join(argv)` makes `["a b"]` and `["a","b"]` collide | Substantive | `runcache/key.py:12` | 2 |
| CLI key depends on the caller's shell `PATH`, and its test only checks the shape of the output | Substantive | `runcache/__main__.py:11`, `tests/test_cli.py:19` | 2 |
| Unclaimed `artifact_dir` signature change and `safe_name` space replacement | Substantive | `runcache/artifacts.py:6,14` | 2 |
| `key.py` docstring presents `PATH` text as the identity of the tools | Substantive | `runcache/key.py:6-10` | 1 |
| Missing boundaries: missing `PATH`, empty argv, and each input varied alone | Substantive | `tests/test_key.py` | 3 |
| No red-run or mutation evidence stated | Substantive | commit message | 6 |
| Existing stored entries are orphaned by the key change, not stated | Taste | `runcache/key.py` | 3 |
| Repeated `env` literal in tests | Taste | `tests/test_key.py` | 3a |
