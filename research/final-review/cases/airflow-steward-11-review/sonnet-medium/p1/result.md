Final-review report for `2efe27f..HEAD` (one commit, `1b569a8`, "ci(secure-agent): add credential-isolation setup + pinned-tool manifest (#11)").

**What this review did not do.** There was no separate task statement, so the claimed cases come from the commit message and the docs it adds. I did not load `english-developer-style`, `test-authoring` or `apm-authoring`, so no finding cites their sections. `comment-drift.py` was not run: the change has no JVM code, and shell and Markdown are outside its parse. I did run `bash -n` and `shellcheck` on both scripts; both were clean. I also ran `claude-iso.sh` under bash and under zsh, with a stub `claude` binary.

This change has two kinds of content, so I used the §2a analogues for the Markdown, TOML and JSON, and the code items for the two shell scripts.

## Item 1: Comments consistent with the code and with each other

Analogue used: statements one file makes about another file or about itself.

1. **Substantive: "Three-layer defence" lists four layers.** `secure-agent-setup.md:69` and its TOC entry (line 7) say three layers, but the table at lines 71–76 has layers 0–3. The commit message says four. `AGENTS.md` and `README.md` don't count them. Rename the heading and the TOC entry.
2. **Substantive: the `claude-iso.sh` comments contradict the code.**
   - Lines ~78–84 say a variable set "on the invocation line" is preserved because "it is present in our env exactly when it was passed explicitly".
   - The next sentence says only variables named in `CLAUDE_ISO_ALLOW` are preserved, and I confirmed that is the code's behaviour.
   - The following paragraph says "we can't reliably tell", which contradicts the first.
   - Delete the first and third paragraphs. Keep one sentence: "only variables named in `CLAUDE_ISO_ALLOW` are passed through".
3. **Substantive: `check-tool-updates.sh` ("Note: this lexical comparison…").** The comment describes a `<` comparison used for ordering. The code does `==` and labels every other value an "upgrade candidate". Rewrite the comment to say that.
4. **Substantive: the doc says the sandbox proxy is bypassed by Bash network egress** (`secure-agent-setup.md:218`: "network egress via Bash bypasses the sandbox proxy"). That contradicts the doc's own Layer 1, which sandboxes Bash subprocesses. If it is true, say why; otherwise reword it to "denied so the agent can't fetch arbitrary URLs".
5. **Substantive: the doc says the agent "should never see" the `gh` token** (`secure-agent-setup.md:236–241`, same claim for `~/.config/apache-steward/`).
   - `Read(~/.config/gh/**)` blocks only the Read tool.
   - `~/.config/gh/` is in `allowRead` for every Bash subprocess.
   - So `cat ~/.config/gh/hosts.yml` or `gh auth token` run from the agent's Bash tool still prints the token into context.
   - State the real guarantee, and add this path to "Residual risks".
6. **Substantive: the layer table says Layer 2 covers "Read/Edit/Write/Bash"** (`secure-agent-setup.md:75`). `settings.json` denies only `Read(...)` and `Bash(...)`. Fix the table, or add Edit and Write rules.
7. **Substantive: the `/schedule` claim.**
   - Lines 163–175 call `/schedule` "the framework's slash-command" and say the scheduled agent "runs in the same secure setup".
   - `/schedule` is a Claude Code command that creates cloud-run routines. A cloud routine does not run in the local `claude-iso`, bubblewrap or Seatbelt setup.
   - Drop the claim, or say where the routine runs and what limits it.
8. **Substantive: `claude-iso.sh` documents `~/.zshrc`, but the file does not work in zsh.**
   - `secure-agent-setup.md:250–254` says to source it from `~/.bashrc` or `~/.zshrc`.
   - Under zsh, `zsh -c 'source claude-iso.sh; claude-iso a'` fails with `claude_iso_main:37: bad substitution`. That is `${!var-}`, which only bash supports.
   - Either say bash only, or make the indirection portable.
9. **Substantive, wording: "SSH_AUTH_SOCK … the socket alone is harmless"** (`claude-iso.sh`, passthrough list). Any Bash subprocess can use the agent socket to sign with the user's keys. `ask` only gates the `git push` form. Reword it, and add the socket to "Residual risks".
10. **Taste:** `pinned-versions.toml` carries `install.brew = "# brew tap … (when available)"`, which is a comment stored as a command. The npm comment says `--no-save` keeps a global install from drifting a local lockfile, but `--no-save` has no effect on `-g`.

**Terms.** The change coins no terms. `cooldown`, `pin` and `layer` all have a source in the repo, in `pyproject.toml` and `dependabot.yml`.

## Item 2: Claimed cases covered

Analogue used: each claimed behaviour, matched to the file that makes it true and to a run that checks it.

| Claim | Evidence |
| --- | --- |
| `prek run --all-files` passes | Stated in the commit message; not re-run. |
| The script prints the status table | Stated; the output pasted in the commit message is inconsistent (finding 11). |
| `settings.json` parses | Stated; I did not re-run it. |
| The sandbox actually denies reads | The commit message says it is untested ("first invocation after merge will exercise it"). |
| The Verification commands (doc, lines 313–317) | None. No script or CI job runs them. |
| The apt and dnf install commands | None. |
| `claude-iso` strips the environment | I ran it: bash works, and `GH_TOKEN` is dropped unless named in `CLAUDE_ISO_ALLOW`. |

11. **Substantive: the pinned `socat` release date is unverified and contradicts the commit message's own run.**
    - The manifest and the doc say `socat 1.8.1.1` was released `2026-03-13`.
    - The script run pasted in the commit message reports upstream `2026-02-12` for the same version.
    - Correct the date, or explain the difference. The cooldown claim still holds, but the manifest is meant to be the evidence.
12. **Substantive: the install commands are not checked against distro packages.**
    - `apt-get install bubblewrap=0.11.1-*` and `dnf install bubblewrap-0.11.1` pin the upstream release number. The check script compares against upstream GitHub, not against what the distro ships.
    - If a distro does not carry that version, the documented command fails with "Version not found".
    - The request is a run of each command on a current Debian, Ubuntu and Fedora, or a note that the version must come from source or a backport.
13. **Substantive: `check-tool-updates.sh` can't reach socat's upstream from the sandbox it ships with.**
    - It fetches `http://www.dest-unreach.org/…`, which is not in `allowedDomains`.
    - It also uses GNU-only `date -d` and `tac`, so on macOS the `socat` row is always "upstream lookup failed", though the doc lists macOS as supported.
    - Add the host to the allowlist, or document the limitation, and run the script once inside the sandbox.
14. **Substantive: the `ask` list claims more than its patterns match.**
    - The comments say `gh api * -X *` covers "any non-default-method API call" and `-f`/`-F` cover "any payload-bearing" call.
    - This repo's own skills write `gh api -X PATCH repos/...` and `gh api -X DELETE ...` with the flag first (`sync-security-issue/SKILL.md:1353,1390`; `invalidate-security-issue/SKILL.md:482`). The `*` between `api` and `-X` needs a token there, so I expect these to bypass the rule.
    - I could not run Claude Code's matcher here, so this rests on the documented wildcard semantics. The request is a run of `gh api -X PATCH …` under this config.
    - `--method`, `--input` and `--field` are not listed at all.
15. **Substantive: `allowedDomains` omits a host the repo's skills use.** `cveawg.mitre.org` appears 5 times in `tools/` and the skills (the `tools/cve-org` adapter). Add it or say why not.

## Item 3: Boundaries, partitions, and the negative control

Analogue used: configuration and script rules. The change has no tests at all.

- **No negative control for the script.** Nothing exercises the rate-limit or network-failure path, the "no release aged past the cutoff" path, or the "upstream older than the pin" path. The last one would be labelled "upgrade candidate" because of the `==` check.
- **Substantive: no timeouts.** `curl` is called without `--max-time`, and `socat_latest_aged` issues one HEAD per tarball in a loop. A stalled server hangs the weekly job indefinitely. Add `--max-time` and a bound on the loop.
- **Pre-existing state.** The doc tells adopters to copy the file to `<tracker>/.claude/settings.json` and does not say what to do if one exists, or about user-level settings. Add a merge instruction, or a run on a tracker that already has a `settings.json`.
- **The sandbox itself is a partition with no evidence.** The commit message admits Linux and macOS enforcement are unverified.

Because the change is not a skill or an instruction file, there is no table of added instructions.

## Item 3a: Level, placement, and the environment

Analogue used: file layout and registration.

- **Substantive: no CI job runs `bash -n` or `shellcheck`.** Both are clean now, but nothing keeps them clean.
- Placement matches the sibling `tools/<name>/` directories, and `README.md` and `AGENTS.md` link to the new doc. Dependabot (7-day cooldown) and `pyproject.toml` (`exclude-newer = "7 days"`) both exist, so those claims hold.

## Item 4: Names by content, not by position

`none`. Checked the new headings and cross-references. The "step 5 above" reference at `secure-agent-setup.md:174` is correct, but it is positional and breaks if steps are inserted.

## Item 5: The failure report

Analogue used: what a failure tells the reader to look at.

- **Substantive: the Verification block does not say what a failure looks like.** Lines 315–317 print only "→ permission denied" or "empty", with no way to tell a real denial from a command that is missing or mistyped.
- `check-tool-updates.sh` prints "upstream lookup failed (rate limit / network)" for every failure, including a parse error or an absent GNU tool. It hides the real cause.

## Item 6: What the writer says it verified

For the scripts, `shellcheck` and `bash -n` pass, which I ran. The writer states a green `prek`, a table printed by the script, and valid JSON. It names no red run, and none of the stated checks could fail on a wrong rule. The sandbox enforcement is stated as untested. I did not run `prek`.

## Item 7: Siblings of the change

- **Set of tools:** `bubblewrap`, `socat` and `claude-code` are listed in the TOML, `README.md`, the doc table and the check script. The `case` in `check-tool-updates.sh` hardcodes the three names, so adding a fourth tool in the manifest silently yields "upstream lookup failed". Not a finding at this size, but note it.
- **Set of domains:** the `allowedDomains` gap is finding 15.
- **Set of write commands:** the `ask` list covers `issue edit`, `issue comment`, `pr edit` and `pr create`. Other visible-to-others writes are absent (`gh pr comment`, `gh pr review`, `gh pr close`, `gh issue reopen`, `gh issue delete`). The skills use few of them, so I report this as **taste**.
- **Stale text:** nothing else in the repo states the old behaviour, because the change adds only new behaviour.
- **Sibling call sites:** none, because the scripts are new.

## Item 8: Cases added at one site

`none`. The branch is one commit, so no member has three steps.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| "Three-layer defence" heading over a four-layer table | Substantive | `secure-agent-setup.md:69` | 1 |
| `claude-iso.sh` comments contradict `CLAUDE_ISO_ALLOW` behaviour | Substantive | `tools/agent-isolation/claude-iso.sh` (~78–95) | 1 |
| Comment says `<` comparison, code uses `==` | Substantive | `check-tool-updates.sh` (comparison note) | 1 |
| "Bash bypasses the sandbox proxy" contradicts Layer 1 | Substantive | `secure-agent-setup.md:218` | 1 |
| "Agent never sees the `gh` token" is not true of Bash | Substantive | `secure-agent-setup.md:236` | 1 |
| Layer 2 claims Edit/Write rules that do not exist | Substantive | `secure-agent-setup.md:75` | 1 |
| `/schedule` claimed to run in the local secure setup | Substantive | `secure-agent-setup.md:163` | 1 |
| `claude-iso.sh` documented for zsh, fails with "bad substitution" | Substantive | `secure-agent-setup.md:250` | 1 |
| "SSH_AUTH_SOCK is harmless" is wrong for Bash subprocesses | Substantive | `claude-iso.sh` (passthrough list) | 1 |
| `install.brew` is a comment stored as a command; `--no-save` comment misleading | Taste | `pinned-versions.toml` | 1 |
| socat release date contradicts the commit's own output | Substantive | `pinned-versions.toml`, `secure-agent-setup.md:97` | 2 |
| apt and dnf pins not checked against distro packages | Substantive | `secure-agent-setup.md:114` | 2 |
| Check script's socat lookup blocked by the sandbox and GNU-only on macOS | Substantive | `check-tool-updates.sh` (`socat_latest_aged`) | 2 |
| `gh api -X` and `--method` forms may bypass the `ask` rules | Substantive | `.claude/settings.json`, `secure-agent-setup.md:229` | 2 |
| `cveawg.mitre.org` missing from `allowedDomains` | Substantive | `.claude/settings.json` | 2 |
| No timeouts on `curl` in the weekly script | Substantive | `check-tool-updates.sh` | 3 |
| No CI for `shellcheck` or `bash -n` | Substantive | `.github/workflows/` | 3a |
| Verification block does not say what a real denial looks like; lookup failure message is generic | Substantive | `secure-agent-setup.md:313` | 5 |
| `ask` list misses other visible-to-others `gh` writes | Taste | `.claude/settings.json` | 7 |
