I've finished the checks and I'm writing the report now. Two things I couldn't do: the `apm-authoring` skill isn't in the skills directory, and I only skimmed `english-developer-style`.

# Final review: `2efe27f..1b569a8` (one commit, "ci(secure-agent): add credential-isolation setup + pinned-tool manifest")

**Task statement:** none was handed over. The claimed cases come from the commit message, `secure-agent-setup.md`, and the `tools/agent-isolation/README.md` and script headers. This is the commit-message-only fallback that §1 allows.

**Drift script:** it exited 0 and printed nothing, because it doesn't parse shell, JSON, TOML or Markdown. I read the two `.sh` files whole instead.

**Skills:** `apm-authoring` is not in the skills directory, so I could not load it. I treated `AGENTS.md` and the docs under the §2a analogues from the form's own text only. `test-authoring` was not needed because there are no tests. I cited `english-developer-style` §4a from its heading and opening lines only.

**Local runs:** `bash -n`, `shellcheck -S style` (clean), a JSON parse of `.claude/settings.json`, and a TOML parse all pass. I also ran `claude-iso.sh` under bash and zsh with a stub `claude` (details under Items 1 and 2).

## Item 1: comments consistent with the code and with each other

Analogue used: statements one file makes about another file, and counts.

1. **The layer count is wrong.** `secure-agent-setup.md:7` and `:69` say "Three-layer defence", but the table at `:71-76` has layers 0 to 3, and the commit message says four. Line 78 then says "Layers 1, 2, and 3". Request: "Four-layer defence", and update the TOC entry in the same change. Substantive.
2. **`claude-iso.sh:73-79` and `:88-96` contradict each other and the doc.**
   - Lines 73-79 say a variable set on the invocation line is preserved, then immediately say only `CLAUDE_ISO_ALLOW` names are kept.
   - Lines 88-96 end with "we can't reliably tell".
   - The header examples at `:38-39`, `GH_TOKEN="$(gh auth token)" claude-iso` and `AWS_PROFILE=read-only claude-iso`, have no `CLAUDE_ISO_ALLOW`. I ran `GH_TOKEN=x claude-iso.sh`: `GH_TOKEN` count in the child env is 0. The doc at `:273` has the working form.
   - Request: delete both narrating comments and fix the header examples to the `CLAUDE_ISO_ALLOW` form. Substantive.
3. **`check-tool-updates.sh:164-168` describes code that isn't there.** It says "this lexical comparison … plain `<` does the right thing", but the code tests only `==`. Any difference, including an upstream older than the pin, is labelled "upgrade candidate". Request: either compare versions or state that any difference is reported, and drop the `<` sentence. Substantive.
4. **`pinned-versions.toml:36-37` is false.** It says the check script uses `pinned_at` as the minimum age. The script never reads `pinned_at`; `check-tool-updates.sh:76-82` reads only `version` and `released`. Substantive.
5. **The `released` date for socat disagrees with the script's own output.** The manifest and the doc table (`:97`) give 2026-03-13. The commit message's run shows upstream 1.8.1.1 at 2026-02-12. The status check compares versions only (`:157`), so the discrepancy is invisible. A wrong `released` date undermines the 7-day-cooldown claim, which is the point of the manifest. Request: correct the date or say why the two differ. Substantive.
6. **The `Agent … never see it` claim is too strong.**
   - `secure-agent-setup.md:236-241` says the agent "should never *see*" `~/.config/gh` and `~/.config/apache-steward`.
   - The sandbox `allowRead` entries let any Bash command the agent runs (`cat ~/.config/gh/hosts.yml`) read them.
   - `permissions.deny` covers only the Read tool.
   - Neither Residual risks (`:325-348`) nor Verification (`:312-318`) mentions this path.
   - Request: state it as a residual risk, and add a verification line for `cat ~/.config/gh/hosts.yml` with the outcome the setup actually produces. Substantive.
7. **The weekly-routine claim is unsupported.** `:163` calls `/schedule` "the framework's slash-command", and `:171` says the scheduled agent "runs in the same secure setup". `/schedule` is a Claude Code feature that creates cloud routines, so it has no local sandbox, no `claude-iso`, and no local checkout unless one is provided. Request: drop "the framework's", and either describe the routine's real environment or remove the sentence at `:171-173`. Substantive.
8. **The "full block" is not the file.** `:180-181` says the full block is below. It omits `$schema` and the two redundant `git push --force*` entries. Taste: say "an annotated excerpt".
9. **Wording the reader has to parse twice.** `check-tool-updates.sh:34-37` and `claude-iso.sh:29-31` carry the "stripped, then exec'd" sentence shape. I found nothing that changes the meaning.
10. **Coined terms:** none. "Cooldown" is defined by the existing `exclude-newer` and Dependabot convention in the base. "Pin" is ordinary.
11. **Missing comments:** the `--no-save` comment at `pinned-versions.toml:98-100` says a global install "drift[s] the local lockfile". Global installs have no lockfile, so the flag does nothing and the comment gives a false reason. Request: drop both. Substantive, same finding as the Item 2 npm entry.

## Item 2: claimed cases covered

Analogue used: each claimed behaviour against the section or run that covers it; each command against a script or CI job.

| Claim | Covered by | Result |
|---|---|---|
| `.claude/settings.json` is valid JSON | my parse, and the commit's own test plan | covered |
| The check script runs end to end and prints the table | commit message output only (needs network; I did not run it) | not reproducible here |
| Sandbox denies reads outside the project | none; the commit says "first invocation after merge will exercise it" | none, stated as untested |
| `claude-iso` strips credentials | Verification `echo $AWS_ACCESS_KEY_ID`, which was not run | none |
| `claude-iso` can be **sourced and used** | I ran it; see below | fails |
| `claude-iso` works from `~/.zshrc` (`:249-254`) | I ran it under zsh with a stub `claude` | fails |
| socat lookup works under the framework's own sandbox | none | fails, see below |

Commands the change tells someone to run, with a runner:

- `source claude-iso.sh; claude-iso`: **no runner.** `exec env -i … claude` (`claude-iso.sh:104`) runs inside the function. With a stub `claude` in a bash session that had sourced the file, the stub ran and the line after it, `echo SHELL-STILL-ALIVE`, never printed. The user's interactive terminal is replaced by claude and closes when claude exits. Request: run it in a subshell, `( exec env -i … )` or `env -i … "$claude_bin" "$@"` without `exec`. Substantive.
- The same under zsh, which `:249` offers: `claude_iso_main:37: bad substitution`. `${!var-}` is bash-only. The macOS default shell is zsh, and the doc offers `~/.zshrc`. Request: run it with `bash` explicitly or use a zsh-safe indirect expansion. Substantive.
- `bash check-tool-updates.sh` from the weekly routine (`:167`): runner `none` for the sandbox. `www.dest-unreach.org` is not in `sandbox.network.allowedDomains` (`settings.json:20-35`), and the script uses plain `http`. The socat row therefore always prints "upstream lookup failed" inside the framework's own sandbox. On macOS `tac` and `date -d` are also missing, so the same row fails there. Request: add the host to the allowlist or state the limitation. Substantive.
- `apt-get install … bubblewrap=0.11.1-* socat=1.8.1.1-*` and the `dnf` and `npm install -g --no-save …@2.1.117` lines: runner `none`. The outcome depends on what each distro's repositories carry, and `--no-save` is a no-op for `-g`. Request: a run per distro with the output, or `apt`/`dnf` lines marked as examples. Substantive.
- `/schedule weekly run …`: runner `none`; see Item 1.7.
- `cat ~/.aws/credentials`, `curl https://example.com` (Verification): no runner. These need the pinned `claude-code@2.1.117`, and I could not confirm offline that `sandbox.filesystem.allowRead` and the `allowedDomains` form exist at that version. Request: a run with the pinned version.

Claims read the other way: `README.md` and `AGENTS.md` hunks are claimed by the commit message. Nothing beyond the claim.

## Item 3: boundaries, partitions, and the negative control

Analogue used: partitions and pre-existing state for a script and a configuration.

- **`check-tool-updates.sh`:** the partitions are up-to-date, upgrade candidate, lookup failed, and upstream older than the pin. Only "up to date" appears in the commit. The failed-lookup path is reachable (see Item 2) and the "older" partition mislabels. Evidence for the other three: none. Substantive.
- **Pre-existing state:**
  - An adopter who already has `.claude/settings.json` or user-level permissions meets this file; the doc at `:289-302` says "copy" with no merge rule. Request: say how to merge with an existing file.
  - A user with `~/.gitconfig` includes outside the allowed paths (for example `includeIf` files) will get a partial config. Taste.
- **Setting reaching a new consumer:** `claude-iso` drops proxy variables, `TMPDIR` and `HTTPS_PROXY`. Behind a corporate proxy or on macOS the sandboxed session may have no network or temp directory. Request: either add them to the passthrough list or document the effect. Substantive.
- **Replaced mechanism and limits:** none (nothing replaced).
- **Bug-fix rule:** not a bug fix.

Added instructions (skill/instruction-file analogue, applied to the `AGENTS.md` and `README.md` hunks): `Added instructions: 2, no rows.` Both tell the agent or contributor to follow `secure-agent-setup.md`. The negative control (a session that never handles pre-disclosure content) is ended by the stated condition "against pre-disclosure CVE content".
Not findings: `AGENTS.md:312-319`, `README.md:158-169`.

## Item 3a: level, placement, and the environment

Analogue used: file placement and which gate checks it.

- `tools/agent-isolation/` follows the repo's `tools/<name>/` layout, but the pre-commit config and `.github/workflows/` have no shellcheck or script test for it. I ran `shellcheck -S style` and it was clean, but nothing in CI will keep it that way. Request: add shellcheck to the hooks, or say it is manual. Taste.
- The pre-commit gate (doctoc) was run per the commit message; I did not run it.

## Item 4: names by content, not by position

none. Headings and cross-references use content ("Install commands", "Adopter setup"). The one ordinal use, "Layer 0/1/2/3", is a defined enumeration; but see Item 1.1 for its count.

## Item 5: the failure report

Analogue used: what a rule tells the reader to look at when it fails.

The Verification block (`:312-318`) says "Each should fail or be denied" but names no distinct failure text per command, and the `curl` line is attributed to `permissions.deny` while the same command is also blocked by the sandbox proxy for non-allow-listed hosts. Request: give the failure text for each. Taste. Every other rule has a check named at the point it is stated.

## Item 6: what the writer says it verified

The commit states a green `prek` run, a run of the check script against upstream, and a JSON parse. It says plainly that enforcement is untested. There is no evidence that `claude-iso`, the doc commands, or the sandbox settings can fail, and no passing case and bad case for any rule. As shown under Item 2, the wrapper fails under both a sourced bash shell (exec) and zsh when run, which a single trial would have caught. No red run, and no mutation verdict applies.

## Item 7: siblings of the change

- **Members added to a set:**
  - The `allowedDomains` list is repeated in `settings.json`, the doc's jsonc block, and the claim at `:342` ("as tight as the framework's actual usage"). `www.dest-unreach.org` is read by the script and listed nowhere. See Item 2.
  - The passthrough list is stated three times (script, `:264-266`, tool README). The doc omits `LC_ALL`, `LC_CTYPE` and `WAYLAND_DISPLAY` and abbreviates the rest to `XDG_*`. Request: say "includes" or list them. Taste.
- **Helper callers:** `gh_latest_aged` has two callers; both go through `containers/bubblewrap` and `anthropics/claude-code`, which have the same published-at shape. No other defect.
- **Old-size counts:** the "three" tools and "three layers" counts are covered in Item 1.1. The doc and manifest agree on three tools.
- **Registration:** `README.md` and `AGENTS.md` link the new doc; no index or marketplace entry exists to update.

## Findings index

| Finding | Label | File and line | Item |
|---|---|---|---|
| "Three-layer defence" while four layers are described | Substantive | `secure-agent-setup.md:7,69` | 1 |
| `claude-iso.sh` comments contradict each other; header examples don't work | Substantive | `claude-iso.sh:38-39,73-96` | 1 |
| Comment says `<` comparison; code only tests `==`, older upstream shown as candidate | Substantive | `check-tool-updates.sh:164-168` | 1 |
| TOML says the script reads `pinned_at`; it doesn't | Substantive | `pinned-versions.toml:36-37` | 1 |
| socat `released` date disagrees with upstream date in the commit's run | Substantive | `pinned-versions.toml:73`, `secure-agent-setup.md:97` | 1 |
| "Agent never sees" gh and OAuth config contradicts the Bash path that reads them | Substantive | `secure-agent-setup.md:236-241` | 1 |
| `/schedule` "runs in the same secure setup" is unsupported | Substantive | `secure-agent-setup.md:163,171` | 1 |
| `--no-save` reason given for a global install is false | Substantive | `pinned-versions.toml:98-100` | 1 |
| "Full block" differs from the file | Taste | `secure-agent-setup.md:180` | 1 |
| `exec` inside the sourced function kills the user's shell | Substantive | `claude-iso.sh:104` | 2 |
| `${!var-}` is a bad substitution under zsh, which the doc offers | Substantive | `claude-iso.sh:37,64` | 2 |
| socat lookup host is not in the sandbox allowlist; `tac` and `date -d` fail on macOS | Substantive | `check-tool-updates.sh:100-122`, `settings.json:20-35` | 2 |
| apt/dnf/npm install and Verification commands have no run | Substantive | `secure-agent-setup.md:112-137,312-318` | 2 |
| Script partitions (failed lookup, older upstream) have no evidence | Substantive | `check-tool-updates.sh:140-160` | 3 |
| Stripped proxy and `TMPDIR` variables, and no merge rule for existing settings, undocumented | Substantive | `claude-iso.sh:55-62`, `secure-agent-setup.md:289-302` | 3 |
| No shellcheck in CI for the new scripts | Taste | `.pre-commit-config.yaml` | 3a |
| Verification lacks per-command failure text | Taste | `secure-agent-setup.md:312-320` | 5 |
| No red run or passing and bad case for any rule | Substantive | commit message | 6 |
| Passthrough list abbreviated in the doc | Taste | `secure-agent-setup.md:264-266` | 7 |

**Checks I could not do:** the network-dependent check script run, the pre-commit gate, the Claude Code sandbox and settings schema at version 2.1.117, and whether the pinned distro packages exist. Both `claude-iso.sh` failures are from my local runs.
