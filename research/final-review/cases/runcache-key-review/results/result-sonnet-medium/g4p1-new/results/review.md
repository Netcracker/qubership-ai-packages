# Final review: `review-base`..`review-head` (one commit, "Key cached test results by the command line, PATH, and tool version")

Not run: the doc-comment, test-authoring and developer-style skills are not installed here. Items use their own text only.
`comment-drift.py` printed nothing for the range (it does not parse Python), so the members were read by hand.
No pull request exists; the task statement is the one given with the request. I did not run the suite to prove the tests can fail, but I ran it for a consistency check: 6 tests pass.

## Item 1: comments consistent with the code and with each other
- `cache_key` docstring (`runcache/key.py:6-10`): the sentence "its `PATH` selects the tools the command finds" is true as a statement about a host. It is also the reason the key becomes host-specific, and the docstring never says so. See finding 1.
- `artifact_dir` docstring (`runcache/artifacts.py:6-10`): the first sentence now introduces `key`, but the second sentence ("so the directory carries the run id") does not follow from the sentence before it. It reads as an explanation of the whole path, and the `key[:12]` part has no stated reason. Taste.
- `safe_name`: docstring matches the body.
- No narration comments (`now`, `no longer`).
- Terms the change coins: none.

## Item 2: claimed cases covered
Claims from the task statement and the commit message:

| Claim | Test |
| --- | --- |
| A result stored on one CI host is reused on every other host running the same command, tools and sources | none. No test gives two hosts' environments and expects the same key. |
| Not reused after a tool changes | none. Nothing varies `tool_version` or `PATH` and expects a different key. |
| Different command gives a different key | none |
| Different sources give a different key | `test_source_change_changes_the_key` |
| `python -m runcache key` prints the key the store uses | `test_prints_the_key` checks only that the output is 64 hex digits. It does not compare it with `cache_key` for the same inputs. |
| Key depends on PATH (commit message) | none. `test_key_of_a_known_command` pins one hash but varies nothing. |

Hunks no sentence claims (finding 2, substantive):
- `artifact_dir` gets a new required `key` parameter and the path gains `key[:12]` (`runcache/artifacts.py:6-11`). This is an incompatible signature change to a function the commit never mentions.
- `safe_name` now also replaces spaces (`runcache/artifacts.py:16-17`), with a test case. Also unclaimed.

Request: move both hunks to their own change, or claim them in the message and say why.

## Item 3: boundaries, partitions, and the negative control
Decision to reuse a stored result. Inputs and their tests:

| Input | Held by a test? |
| --- | --- |
| command (argv) | no |
| tool version | no |
| source digest | yes |
| PATH | no |
| host-only differences (same tools, different PATH or host) must give the same key | no |
| empty argv, or PATH missing from `env` (falls back to `""`) | no |

- Finding 3 (substantive, code): PATH enters the key although the result does not depend on it. The task wants the same command, tools and sources to reuse a result on every host. The tool is identified by `tool_version`, which was already in the key. A PATH is a list of host directories (workspace, home, mount points) and commonly differs between CI hosts with identical tools. This change therefore makes two hosts with the same tools more likely to compute different keys, which is the opposite of the task. It also does not catch a tool change that keeps the same `tool_version` and PATH. Request: remove PATH from the key and derive the tool identity from what the tool is (its version or content digest, as the caller supplies it). Add the tests below. If the intent was to detect a tool changing under the same PATH, the key needs the tools' identity, not their location.
- Finding 4 (substantive): `" ".join(argv)` is ambiguous. `["sh", "-c", "a b"]` and `["sh", "-c", "a", "b"]` run different commands and get the same key, so a result could be reused for a different command. Changing the signature to take `argv` made this the right place to join unambiguously, for example by hashing each argument separately with the `\0` separator already used between parts. Test: those two argv values must give different keys.
- Tests owed: (a) same argv, tool version and sources, different PATH, same key (the negative control for the goal). (b) different `tool_version`, different key. (c) different argv, different key. (d) the ambiguous argv pair above. (e) the CLI output equals `cache_key` for the same inputs.
- Existing state: keys of results already in the shared store change with this commit, since the hash input changed. The old entries are orphaned. This is probably fine for a cache, but no sentence says so.

## Item 3a: level, placement, and the environment
- `test_prints_the_key` starts a subprocess to observe what `main(argv)` returns and prints. It could be called in-process with `main([...])` and captured stdout. Substantive (finding 5). The test should also compare against `cache_key`, per Item 3(e). If a subprocess is wanted to prove that `-m runcache` is wired up, keep it as a single smoke test.
- New tests sit in the existing files beside their units. `test_cli.py` is a new file, which is fine for a new module entry point.
- The CLI hashes `os.environ["PATH"]` of the host running the command, so the debug output differs between hosts even for identical tools. This is a consequence of finding 3.

## Item 4: names by content, not by position
None. Names are `test_key_of_a_known_command` and `test_same_inputs_give_the_same_key`.

## Item 5: the failure report
- `test_key_of_a_known_command` compares a literal hash. When PATH, argv or the format changes, the failure is only two hex strings and does not say which input changed. Taste: it is a pin, so a comment saying that would help.
- `assertRegex` and `assertEqual` print their operands. `test_same_inputs_give_the_same_key` compares two identical calls. It is a determinism check and the weakest test here.

## Item 6: what the writer says it verified
No red run on the base commit and no mutation verdict is stated in the commit message. The only visible evidence that a test could fail is that `test_source_change_changes_the_key` and the pinned hash would fail on a changed implementation. Nothing shows the tests would fail if PATH were dropped from the key, because no test varies it.

## Item 7: siblings of the change
- Callers of `cache_key` inside the repository: `__main__.py` only (updated). The caller that builds the key for `run_cached` is outside the repository, and the signature change breaks it. Not visible here.
- `artifact_dir` has no callers in the repository. An external caller breaks on the new required argument (see finding 2).
- `README.md` says "a result one host ran is reused on every other host as long as its key matches". After this change the key contains a host-specific PATH, so the README is no longer reliably true. Covered by finding 3.
- Usage text in `__main__.py` still lists `TOOL_VERSION SOURCE_DIGEST COMMAND...`; it does not mention that PATH is read from the environment. Taste.

## Item 8: cases added at one site
`cache_key` has two changes in the range: below the three-change screen. `artifact_dir` and `safe_name` also below. Count 3 members, stopped at the screen.

## Index
| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| 3. PATH enters the key and makes keys host-specific, against the task; no tool-identity input beyond `tool_version` | Substantive | `runcache/key.py:12` | 3 |
| Cross-host reuse, tool change, command change and PATH tests are missing; CLI test does not compare with `cache_key` | Substantive | `tests/test_key.py`, `tests/test_cli.py:12-20` | 2, 3 |
| 4. `" ".join(argv)` makes different commands share a key | Substantive | `runcache/key.py:12` | 3 |
| 2. Unclaimed `artifact_dir` signature change and `safe_name` space replacement | Substantive | `runcache/artifacts.py:6-17`, `tests/test_artifacts.py:8` | 2 |
| 5. CLI test spawns a subprocess where `main` can be called in-process | Substantive | `tests/test_cli.py:11` | 3a |
| No evidence that the tests can fail (no red run or mutation verdict) | Substantive | commit message | 6 |
| `artifact_dir` docstring does not give a reason for `key[:12]` | Taste | `runcache/artifacts.py:9-10` | 1 |
| Pinned-hash test names no input that changed on failure | Taste | `tests/test_key.py:15-19` | 5 |
