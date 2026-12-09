**Final review: `2efe27f..HEAD`, one commit, `1b569a8` "ci(secure-agent): add credential-isolation setup + pinned-tool manifest (#11)"**

**Inputs and limits**
- The task statement was not handed over. The claimed cases come from the commit message and the doc claims in `secure-agent-setup.md` and `tools/agent-isolation/README.md`. That is the only source of claims.
- The change is a doc, a config and two shell scripts, so the §2a analogues apply, and I say which one under each item.
- The drift script (`comment-drift.py`) ran and printed nothing, because it does not parse shell, JSON, TOML or Markdown.
- `shellcheck` is clean and `bash -n` passes. I did not run `check-tool-updates.sh` because it needs the network. The writer-reported run is the only evidence of its output.
- `apm-authoring` is not in the skills directory (only `final-review`, `test-authoring` and `english-developer-style` exist). I could not load it, so the instruction-file checks for the `AGENTS.md` and `README.md` hunks are done without it. The table of added instructions is filled from the text of the two hunks.
- There is no previous report, so there is no round table.

---

### Item 1: comments consistent with the code and with each other
Analogue used: every statement one changed file makes about another file or about the repository.

1. **Substantive. `claude-iso.sh:30-31` contradicts the code and the doc.**
   - The header says `GH_TOKEN="$(gh auth token)" claude-iso` and `AWS_PROFILE=read-only claude-iso` inject a credential.
   - The code (`:94-99` and the comment `:101-106`) preserves such a variable only if it is named in `CLAUDE_ISO_ALLOW`.
   - `secure-agent-setup.md:273` correctly uses `CLAUDE_ISO_ALLOW`.
   - A reader who copies the header example gets a session with no `GH_TOKEN` and no `AWS_PROFILE`.
   - Request: use the `CLAUDE_ISO_ALLOW` form in the header.
2. **Substantive. `claude-iso.sh:79-92` and `:101-106` (two comments) say the opposite of what the code does.**
   - The first comment promises to preserve variables set on the invocation line and then says "we can't reliably tell".
   - The second says "we honour it", then retracts.
   - Neither reads as a definition of the behaviour.
   - Request: replace both with one sentence: only names listed in `CLAUDE_ISO_ALLOW` are passed.
3. **Substantive. `check-tool-updates.sh:162-168` describes a comparison the code does not make.**
   - The comment says "plain `<` does the right thing".
   - The code tests `!=` only.
   - Any upstream version that differs from the pin, including an older one, prints "upgrade candidate".
   - The doc (`secure-agent-setup.md:146`) and the header (`check-tool-updates.sh:20`) both say "newer than the pin".
   - Request: compare with `sort -V`, or change the three sentences to "different from".
4. **Substantive. Two unreconciled facts about socat's release date.**
   - The commit message's own run shows socat pinned `released 2026-03-13` against upstream `1.8.1.1` at `2026-02-12`. The script compares the same version on both sides, so one of the two dates is wrong.
   - The manifest's `released` field (`pinned-versions.toml:60`) is the claimed 7-day evidence. It is not backed.
   - Request: correct the date, or state that the two sources measure different things (tarball mtime vs. announcement).
5. **Substantive. `check-tool-updates.sh:17-18` and `README.md:55` say the script "reports".**
   - It also tells the user to run `/schedule`, which `secure-agent-setup.md:161-175` documents. Both describe the same thing consistently, so no finding there.
   - But `secure-agent-setup.md:158` calls it "idempotent and side-effect-free".
   - It makes network calls whose result depends on time, and `.gitignore` shows nothing writes to disk. Idempotent is a defensible word; I report no finding.
6. **Substantive. `secure-agent-setup.md:39-42` says the setup forces every credential-using bash subprocess to run with a narrowed view of the home directory.**
   - `allowRead` lists `~/.config/gh/` and `~/.config/apache-steward/`, which hold the `gh` token and the Gmail OAuth refresh token.
   - The `permissions.deny[Read(...)]` entries for those two paths block only the Read tool, not Bash.
   - Any Bash call (`cat ~/.config/gh/hosts.yml`) can still read them, and the allowed domains include `github.com`.
   - The Residual risks section (`:325-348`) does not list this.
   - Request: add it as a residual risk, or soften `:39-42` and `:236-241` ("the agent should never see it").
7. **Substantive. `secure-agent-setup.md:317` says `curl https://example.com` is "blocked by permissions.deny".**
   - Only a command whose text starts with `curl` is denied.
   - `python3 -c 'urllib…'` and `git`, which `check-tool-updates.sh` itself uses via `curl` inside a script, are not.
   - The sandbox proxy is the real control.
   - The sentence, and the `:218` comment "network egress via Bash bypasses the sandbox proxy", state a false mechanism. Request: say the deny rule is a speed bump and the proxy allowlist is the control.
8. **Substantive. `secure-agent-setup.md:7, 69` say "Three-layer defence", but the table lists layers 0-3 (four).** The commit message says "four layers" and `:78` says "Layers 1, 2, and 3". The heading and its TOC entry (`:7`) are the only place the count is three. Request: rename to "Layered defence" or "Four-layer defence".
9. **Substantive. `secure-agent-setup.md:253, 301` and `tools/agent-isolation/README.md:40, 47` use the path `airflow-steward/`.**
   - `AGENTS.md:20` says the repository is `apache/airflow-steward`, so the path is correct today.
   - But `AGENTS.md:38-48` calls the framework `apache/steward` after the rename, and a prior commit (`b73e240`) was meant to drop Airflow remnants.
   - Request: a neutral `<framework>` placeholder per the placeholder convention at `AGENTS.md:225`.
10. **Substantive. Terms.**
    - `README.md:157-168` and `AGENTS.md:316-320` introduce no new term.
    - "credential-shaped" appears in the README hunk, the commit message, the script header and the doc. It has no source in the field or the base code, and it is never defined. It does not mislead, so I file no finding.
    - "Layer 0" through "Layer 3" are defined once, in the doc table, before their other uses.
    - No coinage found beyond that.
11. **Substantive. Over-compressed sentence.**
    - `secure-agent-setup.md:100-102`: "The pin date floor (`pinned_at` in the manifest) is the day the manifest was last touched; it is the framework's promise that every version above had at least 7 days to settle."
    - It reads as a guarantee about every pin, but a bump of one tool updates `pinned_at` for all three (step 3 of the bump procedure), so the promise holds only for the touched entry.
    - Request: unpack it ("the date of the last edit; entries edited earlier are older than it").

### Item 2: claimed cases covered
Analogue used: the claimed cases and the commands the change tells a reader to run.

| Claim | Covered by |
|---|---|
| `.claude/settings.json` parses as JSON | `python3 -c 'import json…'` in the commit message. I re-ran it: valid. |
| Check script prints the status table | Run output in the commit message. |
| `prek run --all-files` passes | Claimed in the commit message. Not re-run here. |
| Sandbox enforcement works | The commit message states it is **not** tested ("first invocation after merge will exercise it"). |
| Layers 1-3 stop the failure modes listed under Threat model | `secure-agent-setup.md:307-320` lists three commands. None is run by a script or a CI job, so each is `none`. |
| `claude-iso` strips env vars | `echo $AWS_ACCESS_KEY_ID` check (`:316`), `none` in CI. |

Commands the change tells a reader to run, with the script or CI job that runs the same command:

1. `sudo apt-get install … bubblewrap=0.11.1-* socat=1.8.1.1-*`. `none`. The outcome depends on the distro's package versions. Debian and Ubuntu archives seldom carry `0.11.1`, so the glob can match nothing and apt exits with "Version not found". That is a finding.
2. `sudo dnf install bubblewrap-0.11.1 socat-1.8.1.1`. `none`, same cause. Fedora/RHEL versions lag upstream.
3. `npm install -g --no-save @anthropic-ai/claude-code@2.1.117`. `none`. `--no-save` has no effect on a global install (it concerns a local `package.json`), so the comment at `pinned-versions.toml:98-100` about "the local lockfile" does not match what the flag does. The version `2.1.117` was never installed by the writer.
4. `claude-iso` after `source … claude-iso.sh` in a rc file. `none`. See Item 3.
5. `bash tools/agent-isolation/check-tool-updates.sh`. Ran once per the commit message, on a host whose `date` supports `-d`. See Item 3.
6. `/schedule weekly run …check-tool-updates.sh …`. `none`. The scheduled agent runs under the same `.claude/settings.json`, where `dest-unreach.org` (the socat index) is not in `allowedDomains`. That script path always reports "upstream lookup failed" for socat there. See Item 3.

**Substantive.** Commands 1-3 and 6 have no run on the configuration they document. The request is a run per supported distro, or a note stating which is verified.

Hunks beyond the claim: none. Every file is named in the commit message.

### Item 3: boundaries, partitions, negative control
Analogue used: configuration and script, each question applied as written.

- **Substantive. `claude-iso.sh` is not usable from the zsh the doc names.**
  - `secure-agent-setup.md:252` tells the reader to source it from `~/.zshrc`. On zsh, `${!var-}` is a syntax error (`claude_iso_main:37: bad substitution`), and the function is the one `README.md` tells macOS users to use.
  - Under bash the function works.
  - `BASH_SOURCE` is also unset in zsh, so the "sourced vs. executed" test is wrong there.
  - Request: use `${(P)var}`-free code (e.g. `printenv "$var"`), or state bash-only.
- **Substantive. `exec` inside the sourced function replaces the interactive shell.**
  - `claude-iso.sh:111` runs `exec env -i …`. When invoked as the function `claude-iso`, the terminal closes when `claude` exits.
  - I ran the bash case with a stub `claude`: the stub ran and `SHELL-STILL-ALIVE` was never printed.
  - Request: run it in a subshell, `( exec … )`, or drop `exec` in the function path.
- **Substantive. `check-tool-updates.sh` is GNU-only.**
  - It uses `date -d` (`:81, 82`) and `tac` (`:79`). On macOS, `date -d` fails (`illegal option -- d` here).
  - The doc says macOS is a supported host. In the socat branch, the `|| continue` swallows this and falls through to "upstream lookup failed".
  - `bubblewrap` and `claude-code` use Python and are unaffected.
  - Request: use Python for the date parse, or state Linux-only.
- **Substantive. The sandboxed run of the check script cannot reach socat's index.** `http://www.dest-unreach.org/` is not in `sandbox.network.allowedDomains` (`.claude/settings.json:21-36`), and the script is meant to run in that sandbox (via `/schedule`). Request: add the host to the allowlist and the doc table, or drop the socat lookup.
- **Substantive. The `ask` patterns `Bash(gh api * -X *)`, `* -f *`, `* -F *` do not match `gh api -X POST …` or `gh api --method POST …` (settings `:61-63`).** The flag directly after `api` has no preceding argument for `*`, so the most common form is not asked about; `--method` and `--field` are never covered. Request: add `Bash(gh api -X *)`, `--method`, `--field`, `--raw-field` forms, or test them.
- **Substantive. Negative control and pre-existing state.** The only evidence is a fresh run: no test shows a denied command being denied (the three lines at `secure-agent-setup.md:315-317` are unrun). For an adopter who already has `.claude/settings.json` or `settings.local.json`, the doc says "copy" (`:289-291`) and says nothing about merging; copying overwrites existing permissions. Request: a merge note and one run of the three verification commands in a session.
- Limits on the same work (the 7-day `COOLDOWN_DAYS`): the pins in the manifest, the script's constant, `pyproject.toml:65` (`7 days`, with `uv` at `1 day` via `exclude-newer-package`, `:76`) and `dependabot.yml` all use 7. The doc claims the same convention (`:86-89`); the `uv` exception is not mentioned but is not part of this change. No finding.
- Added instructions (`AGENTS.md:312-319`, `README.md:158-168`): 2 instructions ("run the agent in the credential-isolation setup"; "see `secure-agent-setup.md`").

| Instruction | Input it does not serve | What the agent writes there | Condition that ends it |
| --- | --- | --- | --- |
| `AGENTS.md:312` "Run the agent in the credential-isolation setup" | an agent session already launched without `claude-iso`, mid-task | stops or tells the user to restart, though the setup cannot be applied to a live session | "only at session start; a running session reports the gap and continues" |
| `README.md:158` "Run it with the credential-isolation setup" | a macOS user on zsh (Item 3, first bullet) | follows the doc, sources the file, gets a syntax error | "only where the host shell is bash, or after the wrapper supports zsh" |

Not findings: `README.md:160-163` (the 7-day sentence repeats a convention the repo already states and does not instruct).

### Item 3a: level, placement, environment
Analogue used: file placement and registration.
- `tools/agent-isolation/` matches the sibling layout (`README.md`, scripts), and the README says it is not a Python project.
- Registration: the new tool is not listed in `AGENTS.md`'s `References` block, where the sibling `tools/github/`, `tools/gmail/`, `tools/vulnogram/` and `tools/cve-org/` all are. See Item 7.
- Repository gate: `prek`'s `doctoc` hook produced the two TOCs. I did not re-run the hooks, which need the network.
- Finding: none beyond Item 7.

### Item 4: names by content, not by position
Analogue used: headings and cross-references.
- "Three-layer defence" / four layers (Item 1, no. 8) is the only count-by-position problem.
- `step 5 above` (`secure-agent-setup.md:174`) points at the numbered bump list. It is correct, but a position reference; taste, not reported.
- Findings: none beyond Item 1.

### Item 5: the failure report
Analogue used: what each rule tells the reader to look at and how a failure reads.
- **Substantive.** The three verification lines (`secure-agent-setup.md:315-317`) give an expected outcome ("permission denied", "empty", "blocked") but no way to tell a wrong denial from a right one. Request: an expected message or exit code per line.
- `check-tool-updates.sh` prints "upstream lookup failed (rate limit / network)" for every failure, including the socat parse failure above, which is neither. That makes the real cause unreadable. Request: print which step failed.

### Item 6: what the writer says it verified
Analogue used: exemplar and bad case.
- The commit message states a passing run of the check script and a JSON parse. It states no bad case: no run where the script detects a newer pin, no run where a denied command is denied, and no run on macOS or zsh.
- The commit message says the sandbox "will be exercised after merge", so the enforcement claims have no evidence yet.

### Item 7: siblings of the change
Analogue used: places that enumerate or route to the artifact.
- **Substantive.** `AGENTS.md`'s `References` block (end of file) lists every `tools/<name>/` directory, and it does not list `tools/agent-isolation/`. `AGENTS.md:46-52` ("Repo-root files") also does not list `secure-agent-setup.md`. A reader following the file list never meets the new doc, only the one new paragraph in Local setup. Request: add both.
- `README.md:140-168` adds the paragraph to Prerequisites, but the numbered list structure ("### 2. Email connection") is unchanged, and the new paragraph sits under "1." with no heading of its own. Taste, not reported.
- `.gitignore` and `.github/workflows`: no change needed. `dependabot.yml` has no entry for `tools/agent-isolation/`, which is right because it holds no Python or npm manifest.
- `secure-agent-setup.md:301` and `tools/agent-isolation/README.md:40, 47` repeat the `airflow-steward` path (Item 1, no. 9).
- Set-size sentences: the doc and README both name three tools (`bubblewrap`, `socat`, `claude-code`) consistently.

---

### Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Header example injects `GH_TOKEN` without `CLAUDE_ISO_ALLOW`, which the code ignores | Substantive | `claude-iso.sh:30-31` | 1 |
| Two comments say the opposite of what the code does, and retract themselves | Substantive | `claude-iso.sh:79-106` | 1 |
| Comment promises a `<` comparison, code tests `!=`, so an older upstream prints "upgrade candidate" | Substantive | `check-tool-updates.sh:162-173` | 1 |
| Socat pin `released` date (03-13) disagrees with upstream date in the commit's own run (02-12) | Substantive | `pinned-versions.toml:60` | 1 |
| Doc says Bash never sees gh/Gmail tokens, but `allowRead` lets Bash read them and the Residual risks section omits it | Substantive | `secure-agent-setup.md:39-42, 236-241` | 1 |
| `permissions.deny` of `curl` described as the network control; it only matches commands that start with `curl` | Substantive | `secure-agent-setup.md:218, 317` | 1 |
| "Three-layer defence" heading over a four-row table | Substantive | `secure-agent-setup.md:7, 69` | 1 |
| `airflow-steward` path hard-coded in a framework doc | Substantive | `secure-agent-setup.md:253, 301`; `README.md` (agent-isolation) `:40, 47` | 1 |
| `pinned_at` sentence overstates what it guarantees for untouched entries | Substantive | `secure-agent-setup.md:100-102` | 1 |
| Install commands (apt/dnf/npm) never run; versions may not exist in distro archives; `--no-save` comment wrong for a global install | Substantive | `secure-agent-setup.md:110-137`; `pinned-versions.toml:98-101` | 2 |
| `claude-iso` fails with a syntax error in zsh, the shell the doc names | Substantive | `claude-iso.sh:37`; `secure-agent-setup.md:252` | 3 |
| `exec` in the sourced function ends the user's interactive shell | Substantive | `claude-iso.sh:111` | 3 |
| `check-tool-updates.sh` uses GNU `date -d` and `tac`, so it fails on macOS, reported as a network error | Substantive | `check-tool-updates.sh:79-82` | 3 |
| Socat index host missing from the sandbox allowlist the script runs in | Substantive | `.claude/settings.json:21-36` | 3 |
| `gh api` ask patterns miss `gh api -X POST …`, `--method`, `--field` | Substantive | `.claude/settings.json:61-63` | 3 |
| No negative-control run; adopter "copy" instructions overwrite existing settings | Substantive | `secure-agent-setup.md:289-291, 312-318` | 3 |
| Verification lines give no expected message, and the check script reports every failure as "rate limit / network" | Substantive | `secure-agent-setup.md:315-317`; `check-tool-updates.sh:136-141` | 5 |
| `tools/agent-isolation/` and `secure-agent-setup.md` missing from `AGENTS.md` file lists | Substantive | `AGENTS.md:46-52` and References block | 7 |
| Instruction "run the agent in the setup" has no end condition for a running session | Substantive | `AGENTS.md:312` | 3 |
| Instruction in README fails for zsh | Substantive | `README.md:158` | 3 |

Checks not done: the drift script cannot parse shell, JSON, TOML or Markdown; `apm-authoring` was not available; I did not run the network-dependent script or the `prek` hooks.
