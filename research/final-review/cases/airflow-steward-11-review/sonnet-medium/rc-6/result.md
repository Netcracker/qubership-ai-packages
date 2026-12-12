I've finished gathering evidence and am now writing the final review report.

# Final review: `2efe27f..HEAD` (commit "ci(secure-agent): add credential-isolation setup + pinned-tool manifest (#11)")

**Inputs and limits**
- There is no separate task statement. The claimed cases come from the commit message, so item 2 rests on that source alone.
- The change is docs, JSON config, a TOML manifest and two shell scripts. I used the §2a analogues for the docs and config, and read the shell scripts as code with no tests.
- The drift script was not run. It parses members of source languages, and these files have none that it reads. I ran `bash -n` (clean) and `shellcheck` (no output) instead.
- `apm-authoring` is not in the skills directory, which holds only `english-developer-style`, `final-review` and `test-authoring`. The `AGENTS.md` hunk therefore got no apm-authoring check. I used `english-developer-style` for wording.
- The report does not check style or the AGENTS.md hunk's rules against `test-authoring` §4. It cites no §4 rule.
- Evidence I ran:
  - Sourcing `claude-iso.sh` in bash and running `GH_TOKEN=x claude-iso` replaced the shell. The line after it never ran.
  - `GH_TOKEN` was not passed to the child.
  - In zsh the function fails with `claude_iso_main:37: bad substitution`.
  - On this macOS host, `date -d` fails with "illegal option -- d".

## Item 1: comments consistent with the code and with each other
(Analogue: statements one file makes about another.)

1. `claude-iso.sh:39-41` is false. The usage header says `GH_TOKEN="$(gh auth token)" claude-iso` injects one credential, and so does the comment at `:85-90`. Code `:96-102` keeps a variable only if it is in `CLAUDE_ISO_ALLOW`, and `env -i` drops everything else. `secure-agent-setup.md:273` correctly uses `CLAUDE_ISO_ALLOW`. The comment at `:104-109` retracts `:85-90` mid-thought ("well, actually we can't reliably tell"). Request: one accurate contract, with `CLAUDE_ISO_ALLOW` as the only mechanism, in the header. Delete `:85-90` and `:104-109`.
2. `secure-agent-setup.md:69` says "Three-layer defence", but the table has layers 0 to 3 and the commit says four. The same section says "Layers 1, 2, and 3", and the TOC carries the heading. Request: "Four-layer".
3. `secure-agent-setup.md:180-234` says "The full block is below", but it differs from `.claude/settings.json`. It omits `$schema` and the explicit `git push --force *` and `--force-with-lease *` ask entries. It also compacts the lists. Request: either drop "full" or make the block identical to the file.
4. `secure-agent-setup.md:264-265` lists `XDG_*`. The code passes four XDG variables and also `LC_ALL`, `LC_CTYPE` and `WAYLAND_DISPLAY`, which the doc omits. Request: make the doc list match the array.
5. `check-tool-updates.sh:163-167` describes a lexical `<` comparison that the code does not make. Code `:160` is `==`. Any differing version, including one older than the pin, prints "upgrade candidate". The header `:21-23` says "(a) newer than the pinned versions", but nothing checks that. Request: implement the newer-than check, or state "differs from the pin".
6. `secure-agent-setup.md:218` says "network egress via Bash bypasses the sandbox proxy". This contradicts the sandbox layer, which routes Bash through that proxy. The line `:317` "blocked by permissions.deny" is inconsistent with it. Request: say what the deny rule actually guards.
7. `secure-agent-setup.md:320` says "Each command should produce a denial", but `:316` expects an empty result for `echo`. Request: reword.
8. `pinned-versions.toml:~96` says `--no-save` keeps a global install from drifting a "local lockfile". `-g` does not touch a project lockfile, so the rationale is false. Request: drop the sentence or the flag. It is repeated in the doc and `tools/agent-isolation/README.md`.
9. `secure-agent-setup.md:171-173` says the `/schedule` agent "runs in the same secure setup". The `/schedule` skill creates cloud routines, which do not read the local `.claude/settings.json`. Request: state where the routine runs and which limits it has.
10. Dense sentences: `secure-agent-setup.md:100-102` ("The pin date floor … is the framework's promise that every version above had at least 7 days to settle"), and `pinned-versions.toml` `pinned_at` ("the minimum age the entries below claim to satisfy"). Both mix an age with a date and need two passes. Request: "`pinned_at` is the date the manifest was last edited. Every version below was released at least 7 days before it."
11. Stale repo name: `/path/to/airflow-steward/` in `secure-agent-setup.md:253` and `tools/agent-isolation/README.md`. Commit b73e240 removed Airflow remnants from the framework. This is **taste**.
12. Coined terms: none. `cooldown` and `dogfood` already appear in the repo.

## Item 2: claimed cases covered
Claimed commands and outcomes, with the job or script that runs the same form:
- `bash tools/agent-isolation/check-tool-updates.sh`, which prints a table. No CI job runs it. The sandbox allowlist lacks `www.dest-unreach.org`, so the socat row fails under the dogfooded settings. The check also needs GNU `date -d` and `tac`, so on macOS the socat row never resolves, though the doc supports macOS. **Substantive.** Request: add the host or document the limit, and use a portable `date`.
- The three verification commands (`cat ~/.aws/credentials`, `echo $AWS_ACCESS_KEY_ID`, `curl`). None was run, and the commit admits sandbox enforcement is untested. **Substantive.** Request: a recorded run of all three, plus the two controls in item 3.
- `source … claude-iso.sh; claude-iso`. It does not work as documented. `exec` at `claude-iso.sh:111` replaces the user's interactive shell when the function is sourced, so the terminal closes when claude exits. The documented `~/.zshrc` use fails with `bad substitution` (`${!var-}` is bash-only), so `claude-iso` is unusable there. **Substantive.** Request: run the call in a subshell or drop `exec`, and use bash-only syntax under a bash shebang, or document bash as the only supported shell.
- `/schedule weekly …`, `git check-ignore`, and the install commands. None is run by a job. The apt and dnf pins are untried.
- The commit's own output contradicts the manifest. It shows socat upstream@ 2026-02-12 against the pinned `released = 2026-03-13`, for the same version 1.8.1.1. One date is wrong, or the two measure different things. **Substantive.** Request: reconcile. The 7-day claim for socat rests on this date.
- Other claims, such as "prek passes" and "JSON parses", are asserted without run output.

Claim read the other way: no unclaimed hunk found. The `AGENTS.md` and `README.md` links are claimed.

## Item 3: boundaries, partitions, and the negative control
Added instructions: 1 (`AGENTS.md` "Run the agent in the credential-isolation setup"), no rows.
Not findings: `AGENTS.md:312-319`.
- **Missing negative control (substantive).** Verification shows only denials. Nothing shows that the allowed paths still work: `gh auth status` through `~/.config/gh`, `uv run`, `git config user.name`. Request: add these three as controls.
- **Writes.** `sandbox.filesystem` allows reads but sets no write allowance for `~/.cache/uv` or `~/.cache/prek`. The dogfooded repo requires `prek`, and `uv run` writes its cache. They will fail or hit a prompt. Request: run `prek run --all-files` and `uv run` inside the sandbox.
- **Pre-existing state.** Adopter step 2 says to "copy" `settings.json` and gives no merge guidance for an existing `.claude/settings.json` or `settings.local.json`. Request: say how to merge. Also run `claude-iso` once with a pre-existing `ANTHROPIC_API_KEY`. The wrapper drops it, and the doc never says how a user who logs in by key authenticates.
- **Failure mode.** A failed upstream lookup prints "upstream lookup failed (rate limit / network)" and exits 0. A sandbox host denial reads the same, so the table cannot tell the two causes apart.

## Item 3a: level, placement, and the environment
None owed in-process. The scripts have no test and no CI job. `bash -n` and `shellcheck` pass. Request: a CI step with `shellcheck`, and a smoke test of `claude_iso_main` with a stub `claude` (what I did by hand).

## Item 4: names by content, not by position
One: `secure-agent-setup.md:174` "per step 5 above". Request: "per *Bumping a pinned version*". **Taste.** The numbered 4-step list inside `check-tool-updates.sh` (`:177-184`) disagrees with the doc's 5 steps and omits the README and doc table updates (see item 7).

## Item 5: the failure report
`none` (no assertions). The check script's "upstream lookup failed" line is covered in item 3.

## Item 6: what the writer says it verified
No red run for any rule. There are no tests. The commit cites a green `prek` run, a table printed by the script, and a JSON parse. It states that sandbox enforcement is unverified. As item 2 shows, the zsh failure and the `exec` bug would have appeared in one manual run, so the "end-to-end" claim is not met.

## Item 7: siblings of the change
- The versions `0.11.1`, `1.8.1.1` and `2.1.117` are hardcoded in `pinned-versions.toml` (version and install lines), `secure-agent-setup.md` (table and three install blocks) and `tools/agent-isolation/README.md`. The bump procedure (`secure-agent-setup.md:139-156`, and `check-tool-updates.sh:177-184`) lists only the manifest and says to update the doc "if the distro package version string has shifted". That is wrong, because the versions always change. **Substantive.** Request: list every file, or have the docs read the manifest.
- The set of tools (bubblewrap, socat, claude-code) is consistent across README, AGENTS.md, the doc and the manifest. No stale counts except "Three-layer" (item 1).
- The other sibling: the `/schedule` instructions appear in the doc and the check script comment only.

## Added instructions table
`Added instructions: 1, no rows.` (see item 3)

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Usage example and comment say `GH_TOKEN=… claude-iso` injects the variable; code requires `CLAUDE_ISO_ALLOW` | Substantive | `claude-iso.sh:39-41,85-109` | 1 |
| "Three-layer" heading over a four-layer table | Substantive | `secure-agent-setup.md:69` | 1 |
| "Full block" differs from the real `settings.json` | Substantive | `secure-agent-setup.md:180-234` | 1 |
| Passthrough list in the doc differs from the code (`XDG_*`, extra variables) | Substantive | `secure-agent-setup.md:264`, `claude-iso.sh:56-74` | 1 |
| Comment and header describe a `<` and "newer than" comparison the code does not make | Substantive | `check-tool-updates.sh:21-23,163-167` | 1 |
| Comment says Bash egress bypasses the sandbox proxy; contradicts the sandbox layer | Substantive | `secure-agent-setup.md:218` | 1 |
| `--no-save` rationale is false for a global install | Substantive | `pinned-versions.toml` (npm note), doc, tools README | 1 |
| Scheduled routine claimed to run in the local secure setup | Substantive | `secure-agent-setup.md:171-173` | 1 |
| Two dense sentences on `pinned_at` and the pin date floor | Substantive | `secure-agent-setup.md:100-102`, `pinned-versions.toml` | 1 |
| "Should produce a denial" contradicts the empty-result example | Taste | `secure-agent-setup.md:316,320` | 1 |
| Stale `airflow-steward` path | Taste | `secure-agent-setup.md:253`, tools README | 1 |
| Check script fails under the dogfooded allowlist (socat host) and on macOS (`date -d`) | Substantive | `check-tool-updates.sh:85-108`, `settings.json` | 2 |
| Sourced `claude-iso` execs over the user's shell; bash-only syntax breaks `~/.zshrc` use | Substantive | `claude-iso.sh:80,98,111` | 2 |
| Verification commands never run; sandbox enforcement unverified | Substantive | `secure-agent-setup.md:312-323` | 2 |
| socat release date in manifest disagrees with the commit's own script output | Substantive | `pinned-versions.toml` socat entry | 2 |
| No allowed-path negative controls in verification | Substantive | `secure-agent-setup.md:307-323` | 3 |
| No write allowance for uv/prek caches; not run in the sandbox | Substantive | `.claude/settings.json` | 3 |
| Adopter step has no merge guidance for existing settings; API-key auth after env strip undocumented | Substantive | `secure-agent-setup.md:282-305` | 3 |
| No CI check for the shell scripts | Substantive | `tools/agent-isolation/` | 3a |
| "Per step 5 above" refers by position | Taste | `secure-agent-setup.md:174` | 4 |
| Bump procedure lists only the manifest; versions are hardcoded in three files | Substantive | `secure-agent-setup.md:139-156`, `check-tool-updates.sh:177-184` | 7 |

Checks not done: the `apm-authoring` rules for the `AGENTS.md` hunk (skill absent), the drift script (no parsable members), and any run of the sandbox itself or the apt/dnf pins (no network or Linux host).
