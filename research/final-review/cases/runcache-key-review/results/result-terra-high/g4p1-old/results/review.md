# Final review

Reviewed `review-base..review-head`, commit `7a8d4fc`, against the supplied task. There is no pull request. No prior review was supplied. The applicable `test-authoring` skill was read; `pythondoc-authoring`, `english-developer-style`, `change-description-authoring`, and `root-cause-fix` are not installed, so the corresponding checks below use the final-review form's own rules.

## 1. Comments consistent with the code and with each other

None. I checked the changed docstrings of `cache_key`, `artifact_dir`, and `safe_name` against their bodies and the other comments in their files; the change adds no inline comments. The drift script returned no members, so these Python members were checked manually.

## 2. Claimed cases covered

| Claim or case | Test and assessment |
| --- | --- |
| Same command, tools, and sources reuse a result across CI hosts | None. `test_same_inputs_give_the_same_key` uses the exact same environment twice, and `test_second_run_with_the_same_key_reuses_the_result` supplies a literal key on both calls. |
| A changed tool prevents reuse | None. No test varies tool identity or version. |
| Changed sources prevent reuse | `test_source_change_changes_the_key`. |
| Different commands have distinct keys | None. `test_key_of_a_known_command` checks one digest, not another command. |
| `python -m runcache key` prints the key used by the store | `test_prints_the_key` checks only that output looks like a SHA-256 digest; it does not compare it with a stored result's key. |
| Commit `7a8d4fc`: key by command line, PATH, and tool version | `test_key_of_a_known_command` checks one combined value; no test varies PATH or tool version independently. |

**Substantive — cross-host identity** (`runcache/key.py:12`; task: “reused on every other host running the same test command with the same tools over the same sources”). Hashing the literal `PATH` makes `/opt/host-a/bin` and `/opt/host-b/bin` different keys even when the commands resolve to identical tools. The requested reuse therefore still fails. Key on stable tool identities rather than host-specific search paths, and test reuse through a shared store with different host paths (`test-authoring` §4).

**Substantive — tool changes** (`runcache/key.py:12`; task: “not reused after a tool changes”). `PATH` identifies search directories, not their contents: a tool can be replaced in place while `PATH` and the single supplied `tool_version` remain unchanged, including a second tool used by the command. That returns the old result. Include identities that change with each relevant tool, and test a replacement at the same path as well as unchanged tools (`test-authoring` §4).

**Substantive — argument boundaries** (`runcache/key.py:12`; task: “same test command”). Joining arguments with spaces maps `["pytest", "a b"]` and `["pytest", "a", "b"]` to the same key, although they run different commands. A result may be reused for the wrong test invocation. Encode argument boundaries unambiguously and test distinct argument vectors including spaces and empty arguments (`test-authoring` §4).

**Substantive — CLI/store agreement is unverified** (`tests/test_cli.py:19`; task: “printing the key the store uses”). A 64-character hex string need not be the lookup key; `Store` and `run_cached` accept a caller-supplied key and do not compute one themselves. Exercise a result stored and retrieved using the production key path, and compare that key with the CLI output for the same command, environment, version, and sources. Otherwise the debugging command can pass while reporting a different key (`test-authoring` §3).

**Substantive — unclaimed behavior** (`runcache/artifacts.py:6`, `:14`; commit `7a8d4fc`). The commit message claims keying cached results, but also changes artifact directory paths and replaces spaces in artifact names. These changes are not required by the claimed key calculation and can change log locations or cause name collisions. Move those hunks to their own change or claim their behavior in the commit message and provide a run that checks it.

No command line was added or edited. The pull request checks do not apply because there is no pull request.

## 3. Boundaries, partitions, and the negative control

The rule is that results are shared exactly when command, tools, and sources match. Its axes include argument boundaries, host paths, tool identities and versions, and source digest. The tests cover a changed source digest and identical inputs, but not the differing-host, changed-tool, or distinct-command partitions; the requests are in item 2. No test varies the empty or absent PATH, or an empty argument; the argument request in item 2 covers the latter. **Substantive:** add tests for absent and empty `PATH` and its relevant tool-resolution behavior, with a nonempty PATH control, so fallback behavior does not silently select an incorrect result (`test-authoring` §4).

**Substantive — inherited cache** (`runcache/key.py:12`). Adding a field changes every old key, but no test or recorded run starts with entries written by the base version. Test the upgrade with a base-version store and assert the intended miss or migration and subsequent reuse, or document and verify the remedy; otherwise the effect on an existing shared cache is unverified (`test-authoring` §3).

The new consumer reads `PATH` (`runcache/key.py:12`); command execution normally uses it for tool search. The key instead treats the complete search string as identity, including unused directories and host-local paths, causing the cross-host defect in item 2. There is no changed retry mechanism or limit.

## 3a. Level, placement, and the environment

None. Key behavior has in-process tests beside the existing key test; the CLI test exercises the process boundary, and the existing store test exercises persistence. No optional service is required. The missing wiring assertion is filed in item 2.

## 4. Names by content, not by position

None. I checked added test names, docstrings, and case identifiers for positional references.

## 5. The failure report

None. The changed assertions use equality, inequality, or regex assertions that print their operands; the artifact subtests identify the input by name.

## 6. What the writer says it verified

Neither a red run on the base nor a mutation verdict is stated in the commit or supplied material. The fixed expected digest checks an implementation value; the identical-input test also passes if the function always returns a constant. Request evidence that the regression tests fail for the relevant defect (`test-authoring` §1).

## 7. Siblings of the change

`cache_key` has one production caller, `runcache/__main__.py:11`, and the calls in `tests/test_key.py`; the CLI shares the key defects in item 2. `artifact_dir` has no in-repository callers; `safe_name` is called only by its test. `Store.get`, `Store.put`, and `run_cached` consume supplied keys, so their shared-store path needs the wiring test requested in item 2. The README describes reuse conditional on matching keys and does not assert the old key format. No other sibling of the changed behavior was found.

## 8. Cases added at one site

None. The range contains one non-merge commit, so no non-test member meets the three-change screen. The history drift script returned no entries.

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Host-specific PATH prevents reuse | Substantive | `runcache/key.py:12` | 2 |
| Tool replacement can reuse a stale result | Substantive | `runcache/key.py:12` | 2 |
| Argument boundaries collide | Substantive | `runcache/key.py:12` | 2 |
| CLI output is not checked against the store key | Substantive | `tests/test_cli.py:19` | 2 |
| Artifact changes are unclaimed | Substantive | `runcache/artifacts.py:6,14` | 2 |
| Empty and absent PATH lack coverage | Substantive | `runcache/key.py:12` | 3 |
| Existing cache transition lacks evidence | Substantive | `runcache/key.py:12` | 3 |

The drift script does not parse Python members; the changed members and the single-commit history were checked manually.
