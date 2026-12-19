# Final review

Reviewed `review-base..review-head` (commit `751b922`) against the supplied task. There is no pull request or previous report. `test-authoring` is available; `pythondoc-authoring`, `english-developer-style`, `change-description-authoring`, and `root-cause-fix` are not installed.

## 1. Comments consistent with the code and with each other

None. Manually checked changed docstrings and comments in `runcache/key.py` and `runcache/artifacts.py`. The PATH sentence describes lookup; failure to identify tools is filed under item 3.

## 2. Claimed cases covered

| Claim and source | Test |
| --- | --- |
| Same command, tools and sources reuse across hosts (task) | None. `test_same_inputs_give_the_same_key` compares a key with itself; `test_second_run_with_the_same_key_reuses_the_result` uses a literal key and one store. |
| A tool change prevents reuse (task; commit claims tool version) | None varies a tool version or selected tool. |
| Sources matter (task) | `CacheKeyTest.test_source_change_changes_the_key` checks inequality, but not that work runs again. |
| Command line affects the key (task and commit) | `test_key_of_a_known_command` checks one digest, without comparing commands or argument boundaries. |
| PATH affects the key (commit) | None compares PATH values; the fixed digest encodes one PATH. |
| `python -m runcache key` prints the store's key (task) | None. `KeyCommandTest.test_prints_the_key` checks only the output shape. |

**Substantive — missing claimed-case tests** (`tests/test_key.py:14`, `tests/test_cli.py:11`). Add the missing cases, including CLI/store key equality and observable hits and misses. A 64-character string or self-comparison can pass while the promised behavior is broken. See `test-authoring` §4, *The inputs of a decision to reuse a result*. The diff adds no documented command line; the task's CLI invocation is covered by the parity claim above.

**Substantive — unrelated behavior omitted from commit message** (`runcache/artifacts.py:6`, `runcache/artifacts.py:14`; commit `751b922`). The commit claims result keying but also changes the `artifact_dir` API and log layout and makes `safe_name` replace spaces. These are not necessary to compute a result key. Move them to a separate change or claim the behaviors and provide runs that check them; otherwise reviewers and users cannot tell that log paths and names changed.

## 3. Boundaries, partitions, and the negative control

**Substantive — PATH is not tool identity** (`runcache/key.py:12`). Different installation paths such as `/usr/bin` and `/opt/bin` yield different keys even when they select identical tools; the same PATH can select different executables on different hosts or after an in-place replacement. The supplied `tool_version` can identify the version passed in, but PATH neither identifies all selected tools nor detects a changed tool when that string is unchanged. Key on stable identities of the tools actually used and test equivalent tools at different paths and changed tools at the same path. Otherwise hosts miss valid hits or reuse stale results. See `test-authoring` §4, *The inputs of a decision to reuse a result*.

**Substantive — command argument boundaries are lost** (`runcache/key.py:12`). `["pytest", "a b"]` and `["pytest", "a", "b"]` both serialize to `pytest a b`, although they are different commands. A direct evaluation confirmed their keys are equal. Encode argument boundaries unambiguously and test both commands: otherwise a result for one invocation can be returned for the other.

**Substantive — reuse partitions and inherited cache are untested** (`tests/test_key.py:6`, `tests/test_store.py:7`). Under `test-authoring` §3 and §4, exercise the shared store with different host PATHs selecting equivalent tools (assert the run is skipped), changed tool identity, changed command, and changed sources (assert the run occurs); retain a same-input control. Test empty or missing PATH and empty arguments where supported. The store test uses a literal key and covers none of these decisions. Seed a store with an entry produced by the base version and check the intended transition; current tests start fresh, while the key format changes how existing entries are found. Otherwise regressions and upgrade behavior remain unknown.

The environment newly read is `PATH` (`runcache/key.py:12`), already consumed by command lookup. Its directory-list values are now also hashed verbatim, producing the misses above. No changed waiting mechanism or configurable work limit was found.

## 3a. Level, placement, and the environment

None. Key computation is tested in-process beside existing tests; the CLI test crosses the process boundary needed to check the command. No optional prerequisite or runner budget conflict is established. Missing CLI parity is filed in item 2.

## 4. Names by content, not by position

None. Reviewed changed identifiers, test names, and comments for positional references.

## 5. The failure report

None. Changed tests use comparison or regex assertions that report operands, and artifact subtests identify inputs by name (`test-authoring` §7 and its `unittest` reference).

## 6. What the writer says it verified

**Substantive — no evidence that regression tests fail** (commit `751b922`; `tests/test_key.py`, `tests/test_cli.py`). Neither a red run on the base showing the defect nor a mutation verdict is stated. Supply either for the corrected regression tests; a passing suite alone does not establish that they detect the defect (`test-authoring` §1). The review did not run the suite to manufacture the writer's evidence.

## 7. Siblings of the change

Searched every occurrence of `cache_key(`, `artifact_dir(`, and `safe_name(`. `cache_key` is called by the CLI and key tests; the CLI shares the key defect in item 3. `artifact_dir` has no in-repository caller; `safe_name` has only its test. `Store` and `run_cached` accept an already computed key and have no automatic connection to `cache_key`; missing end-to-end coverage is in item 2. The README describes reuse conditional on matching keys and does not claim an old key format. No other sibling site was found.

## 8. Cases added at one site

None. The range contains one non-merge commit, so no production member reaches the three-change screen; no previous report requested outstanding fixes.

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Claimed cases and CLI/store parity lack tests | Substantive | `tests/test_key.py:14`, `tests/test_cli.py:11` | 2 |
| Artifact changes are absent from the commit message | Substantive | `runcache/artifacts.py:6`, `runcache/artifacts.py:14` | 2 |
| PATH is host-specific and does not identify tools | Substantive | `runcache/key.py:12` | 3 |
| Joining arguments loses command boundaries | Substantive | `runcache/key.py:12` | 3 |
| Reuse partitions and inherited cache lack coverage | Substantive | `tests/test_key.py:6`, `tests/test_store.py:7` | 3 |
| No red-run or mutation evidence is stated | Substantive | commit `751b922` | 6 |

The requested `scripts/comment-drift.py` and its history mode could not be run because the script is absent; changed Python members and the one-commit history were checked manually.
