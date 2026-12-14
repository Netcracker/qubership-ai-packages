# Final review of `1b569a8`

Reviewed the single commit in `2efe27f4b3ddb1b2a6cf75cadd39b1e2f078bdf8..HEAD`. The claimed cases come from `git log` for that range, as requested. No separate task statement, PR title, PR description, PR merge base, or previous review was supplied. The review was read-only.

## 1. Comments consistent with the code and with each other

For the shell code I read the comments against the bodies. For the documentation, settings, and `AGENTS.md` I checked cross-file claims and the worked examples.

- **C1 · Substantive. The guide overstates the isolation boundary.** The guide says Bash reads are restricted to the project and says the agent should never see credentials that Bash is allowed to read. The settings deny Bash reads under `~/` with named exceptions, while the tool-level `Read` rules apply to named paths. Those controls do not establish either claim. The settings also leave sandbox availability and unsandboxed execution to runtime defaults. State the actual scope of each control and verify that the pinned runtime refuses to proceed when its sandbox is unavailable. [secure-agent-setup.md:39](secure-agent-setup.md:39)
- **C2 · Substantive. The wrapper describes an environment policy it does not implement.** `claude-iso.sh:39` shows two assignments without `CLAUDE_ISO_ALLOW`, and lines 85 and 104 suggest the wrapper can distinguish inline assignments from exported values. It reads either source identically, and forwards extra variables only when they are named and nonempty. The guide also says `XDG_*` where the wrapper names four specific `XDG_` variables. Under `english-developer-style` §§4 and 4a, replace the recurring undefined “credential-shaped” category in the wrapper, setup guide, root README, and helper README with the actual named-variable rule. Correct the examples and state that an exported allowlist applies to subsequent launches. [claude-iso.sh:85](tools/agent-isolation/claude-iso.sh:85)
- **C3 · Substantive. The manifest gives `pinned_at` a role the checker never uses.** The checker computes its candidate cutoff from the current UTC time and reads only `version` and `released` from each tool table. The guide’s “pin date floor” and the manifest’s claim that the script uses `pinned_at` conflate candidate eligibility with validation of the existing pins. Say which date governs each decision. If existing pins are meant to be validated, make that check explicit. The commit’s sample gives socat a March 13 pin date and a February 12 upstream date for the same version, so that sample alone cannot validate the manifest’s release date. [pinned-versions.toml:42](tools/agent-isolation/pinned-versions.toml:42)
- **C4 · Substantive. The adopter example differs from the checked-in settings.** The section promises the full block, the helper README directs adopters to it, and the parsed example omits the two explicit force-push confirmation entries. The guide’s “Three-layer defence” heading also introduces a table of four layers. Make the checked-in settings the canonical copy, align the annotated example with it, and name the wrapper plus the three settings layers consistently. This is the worked-example check in `apm-authoring` §2. [secure-agent-setup.md:177](secure-agent-setup.md:177)

## 2. Claimed cases covered

The commit includes no named behavioral tests. This maps its claims, and the documentation’s additional claims, to the evidence available.

| Claimed case | Handler or verification |
| --- | --- |
| Clean environment, preserved launch arguments, explicit forwarding | `claude_iso_main`. No named test. Offline Bash probes with a stand-in executable confirmed argument forwarding, omission of an unlisted variable, and forwarding when named. See C2 and T1. |
| Filesystem policy and network allowlist, tool denials, write confirmations | `sandbox.filesystem`, `sandbox.network`, `permissions.deny`, and `permissions.ask`. JSON parsing verifies syntax. No runtime case was recorded for enforcement, ordinary permitted operations, or the adopter copy. See T2. |
| Pinned bubblewrap `0.11.1`, socat `1.8.1.1`, and Claude Code `2.1.117`, each at least seven days old when adopted | The manifest and guide agree. Arithmetic on the recorded dates gives 39, 47, and 7 days, respectively. No named pin-validation test or independent release-date evidence. See C3. |
| Three upstream lookups, a newer eligible candidate, equal version, recent release withheld, and informational output without installs, edits, or PRs | The writer records a live table with three equal versions. The sample contains no upgrade candidate and no independent check that a recent release was withheld. Reading the script supports its reporting-only behavior. The older-version and failure cases are below. See T3 and B1. |
| Weekly proposals under the same isolation policy, with adoption left to the maintainer | The scheduling section and bump procedure describe it. No recorded scheduled run. See T4. |
| Framework configuration and adopter instructions linked from the root prerequisites and local setup | The files and both entry links exist. See C4 and S2 for the example and onboarding paths. |
| Repository hooks and valid checked-in JSON | The writer reports the exact hook and parse commands. I independently parsed the JSON and TOML, checked both shell scripts with `bash -n` and ShellCheck, and ran `git diff --check`. |

For repeated commands, the row covers all documented occurrences. `None` means no matching recorded run or checked-in runner.

| Documented command | Promised result | Matching evidence and dependency |
| --- | --- | --- |
| `sudo apt-get update` | Refresh Debian or Ubuntu package indexes | None. It refreshes the configured indexes, which does not establish that those indexes carry the pins. |
| `sudo apt-get install --no-install-recommends bubblewrap=0.11.1-* socat=1.8.1.1-*` and the manifest’s separate `apt-get install --no-install-recommends` forms for each package | Install both pins or either pin separately | None. APT can select only matching package versions exposed by the configured repositories. No distro release or repository snapshot is specified. |
| `sudo dnf install bubblewrap-0.11.1 socat-1.8.1.1` and the manifest’s separate `dnf install` forms | Install the Fedora or RHEL package pins | None. DNF resolves these package specs against enabled repositories. No Fedora or RHEL release with both builds is demonstrated. |
| `brew install socat`; manifest comment `brew tap anthropics/claude-code` and `brew install claude-code@2.1.117` | Install optional current socat, or use the commented Claude Code alternative when available | None. The formula selects the current Homebrew build. The named tap and versioned formula depend on availability and are presented conditionally. |
| `npm install -g --no-save @anthropic-ai/claude-code@2.1.117` | Install the exact npm version globally | None. The package spec selects that version at install time. The guide identifies no mechanism or run that verifies subsequent sessions stay on that version. |
| `source /path/to/claude-iso.sh` and the full framework and submodule path variants | Define `claude-iso` from `.bashrc` or `.zshrc` | No checked-in runner. Local sourcing succeeded under both shells. The zsh failure occurs when the function runs. |
| `cd ~/code/<tracker>` and `claude-iso` | Launch a clean session rooted at the chosen tracker | None on an adopter checkout. `cd` requires an existing, substituted path. Local stand-in launches exposed T1. |
| `bash claude-iso.sh [claude args ...]` | Launch directly and forward arguments | No checked-in runner. The direct form reported the missing executable and returned 127 with a controlled `PATH`. The sourced form forwarded an argument containing spaces to a stand-in. |
| The `GH_TOKEN="$(gh auth token)"` and `AWS_PROFILE=read-only` examples without `CLAUDE_ISO_ALLOW`, the allowlisted `GH_TOKEN` examples using `gh auth token` or `op read`, and the illustrative allowlist naming `GH_TOKEN AWS_PROFILE` | Forward the selected session variables | None with those credential providers. The shell probe used a synthetic value and confirmed that forwarding depends on the allowlist. See C2. |
| `tools/agent-isolation/check-tool-updates.sh`, `bash /path/to/airflow-steward/tools/agent-isolation/check-tool-updates.sh`, and `bash tools/agent-isolation/check-tool-updates.sh` | Print the candidate table | The commit records the last form with equal versions. None for the other forms, macOS, or execution under the supplied sandbox. The script is executable. See T3 and T4. |
| `/schedule weekly run tools/agent-isolation/check-tool-updates.sh and surface upgrade candidates` | Run weekly under the same setup | None. The outcome depends on Claude Code `2.1.117` recognizing the recipe and the scheduled runtime having the checkout, settings, tools, and permitted network access. |
| `git check-ignore .claude/settings.local.json` | Confirm local settings are ignored | The exact check returned 1 in this checkout. The framework has no matching tracked ignore rule. See T5. |
| `cat ~/.aws/credentials`, `echo $AWS_ACCESS_KEY_ID`, and the guide’s `curl https://example.com` probe | Filesystem denial, empty value, and tool denial, respectively | None under the pinned runtime. The read requires an existing harmless fixture to distinguish denial from a missing file. `echo` can succeed with empty output. The last probe needs the pinned Bash permission evaluator. |
| `prek run --all-files` and the commit’s Python JSON parse | Hook gate and valid JSON | Both reported by the writer. CI runs `prek` with additional flags, and I independently ran the JSON parse. |

- **T1 · Substantive. Two documented launch paths fail their shell contract.** On zsh 5.9, the sourced function reached `${!var-}` and returned `bad substitution`. On Bash, the sourced function’s `exec` replaced the caller, so the test command after it never ran. Keep the sourced caller alive and either support zsh through the Bash entry point or remove the zsh recipe. Add a launch test that checks argument forwarding and return to the calling shell. [claude-iso.sh:79](tools/agent-isolation/claude-iso.sh:79)
- **T2 · Substantive. Installation and enforcement lack evidence on the configurations named.** The test plan defers filesystem enforcement and records no pinned-runtime checks for network filtering or write confirmation. Run the exact install recipes on named supported distro releases, or document the forms that were run. Exercise the checked-in and copied settings on the supported Linux and macOS paths with harmless fixtures, including a permitted operation beside each denial and a confirmation probe that performs no write. Record the version actually launched. This is the real-boundary run in `test-authoring` §3. [secure-agent-setup.md:104](secure-agent-setup.md:104)
- **T3 · Substantive. Any unequal version becomes an upgrade.** The comparator’s comment refers to `<`, but the code tests only equality. An upstream `2.1.116` against a `2.1.117` pin is labeled an upgrade. The GitHub lookup takes the first old-enough record from one page, without checking whether it is the newest eligible stable version. Use version-aware selection and comparison. Add named fixture cases for older, equal, newer, multi-digit version components, and the newest eligible stable release outside the first page. [check-tool-updates.sh:160](tools/agent-isolation/check-tool-updates.sh:160)
- **T4 · Substantive. The scheduled recipe conflicts with the supplied environment.** The settings omit the socat upstream host. On stock macOS, `/bin/date` rejects the checker’s `date -d`; the checker also expects `tac` and Python 3.11 or newer for `tomllib`. The repository implements no `/schedule` command of its own. Document the actual scheduler and prerequisites, then show a run that resolves all three rows from the claimed runtime. A verified host-side recipe would also satisfy the documentation if it is the supported path. [secure-agent-setup.md:161](secure-agent-setup.md:161)
- **T5 · Substantive. The adopter ignore recipe gives no action for status 1.** The guide says Claude Code ignores the file by default, but it does not distinguish a rule in the adopter’s Git configuration from one created by a particular runtime. Say what an adopter should do when `git check-ignore` returns 1 and verify the documented result on a newly scaffolded checkout. [secure-agent-setup.md:303](secure-agent-setup.md:303)

Every behavior-changing hunk falls under the commit’s configuration, wrapper, pinning, checker, or setup-documentation claims.

## 3. Boundaries, partitions, and the negative control

I checked shell input partitions, configuration applied to existing setups, and the scope of the added `AGENTS.md` instruction. The commit adds these mechanisms, so there is no prior checker timeout to compare against.

- **B1 · Substantive. The cooldown has no boundary coverage.** The equal-version sample does not exercise the time comparison. With a fixed clock, use releases one second under seven days old, exactly seven days old, and one second over. Include a response with no eligible release and an upstream failure alongside a successful lookup for another tool. For the launcher, cover an unset, empty, and nonempty explicitly named value, and keep an unlisted inherited variable beside the allowed value. `test-authoring` §4 covers these partitions. [check-tool-updates.sh:53](tools/agent-isolation/check-tool-updates.sh:53)
- **B2 · Substantive. The adopter recipe assumes a fresh settings file.** Copying the template to an existing `.claude/settings.json` can discard adopter-specific settings. The wrapper also drops `GMAIL_OAUTH_CREDENTIALS`, which the current OAuth backend reads, and preserves `XDG_CONFIG_HOME`, which can direct credential lookup outside the listed read exceptions. Test an existing checkout with settings and a non-default credential path. Document how to merge the settings and preserve the intended authentication path. See `test-authoring` §§3–4. [secure-agent-setup.md:289](secure-agent-setup.md:289) · [credentials.py:87](tools/gmail/oauth-draft/src/oauth_draft/credentials.py:87)

Added instructions: 1.

| Instruction | Input it does not serve | What the agent writes there | Condition that ends it |
| --- | --- | --- | --- |
| `AGENTS.md:312` “Run the agent in the credential-isolation setup” | Editing framework documentation with no private tracker access | Requires the Claude-specific launch procedure for the documentation edit | Only when running skills that access private tracker data or pre-disclosure material |

Not findings: none.

## 3a. Level, placement, and the environment

- **L1 · Substantive. CI has no behavioral check for either launcher or checker.** The repository’s `pytest` matrix covers its two Python tools, and `prek` applies document and general hygiene hooks. Use a local stand-in executable for launch behavior and fixture responses for candidate selection. The real pinned-runtime checks in T2 belong at the OS boundary. The guidance is appropriately linked from the root docs, and the repository declares no APM registration gate for it. See `test-authoring` §3 and `apm-authoring` §1. [tests.yml:36](.github/workflows/tests.yml:36)

## 4. Names by content, not by position

- **N1 · Substantive. The scheduler points to “step 5 above” for the safeguard it depends on.** Name the action directly, “the maintainer submits a separate PR for the pin change.” The reference then survives an inserted step. [secure-agent-setup.md:174](secure-agent-setup.md:174)

## 5. The failure report

I checked the scripts’ diagnostics and the guide’s verification recipe as the analogue for test assertions.

- **F1 · Substantive. The verification directions give a passing probe the wrong result.** “Each command should produce a denial” contradicts the empty output expected from `echo`. A missing fixture can also make the filesystem probe fail without testing the policy. Give each probe its own expected status and output, and use an existing harmless fixture for the read checks. See `test-authoring` §7. [secure-agent-setup.md:309](secure-agent-setup.md:309)
- **F2 · Substantive. Checker failures lose their cause or their status.** No eligible release is printed as a rate-limit or network failure. A manifest parser failure occurs in process substitution, so its status can be lost while the script prints the usual footer. Report the tool and cause for lookup failures, distinguish an empty eligible set, and propagate a nonzero status for invalid manifest input. See `test-authoring` §7 and `english-developer-style` §7, “Error and log messages.” [check-tool-updates.sh:150](tools/agent-isolation/check-tool-updates.sh:150)

## 6. What the writer says it verified

None for a red-on-base run, mutation verdict, or known-bad setup rejected by the new rules. The writer reports green hooks, valid JSON, and one live three-row table. The test plan explicitly defers filesystem enforcement. The offline review probes above establish the specific behavior reported here.

## 7. Siblings of the change

The three checker helpers have only the callers in its report loop. The wrapper’s main function has the sourced and direct entry points in the same script. I also checked the repository’s directory map, onboarding, and existing credential consumers.

- **S1 · Substantive. The local upstream checkout is missing from the adopter access instructions.** The fix workflow expects a separate local checkout. If it is under the home directory outside the tracker, the new settings deny it by default and the adopter guide does not connect that failure to the configured checkout. Name this workflow in adopter setup and verify that the intended checkout is available through a narrowly scoped rule. [secure-agent-setup.md:294](secure-agent-setup.md:294)
- **S2 · Substantive. The first-run onboarding path and directory map omit the new setup.** Onboarding takes triagers from per-user config directly to skill invocation. The contributor tree lists `.claude/skills/` as the only child of `.claude/`. Link the isolation guide before the first skill run and add `.claude/settings.json` to the directory map. [new-members-onboarding.md:176](new-members-onboarding.md:176) · [CONTRIBUTING.md:91](CONTRIBUTING.md:91)

## 8. Cases added at one site

None. Per-file history contains one commit, so no shell member or instruction rule meets the three-change threshold. The documentation and settings have no members for this check.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| C1. Isolation guarantee exceeds the configured controls | Substantive | `secure-agent-setup.md:39` | 1 |
| C2. Environment forwarding contract disagrees with the wrapper | Substantive | `tools/agent-isolation/claude-iso.sh:85` | 1 |
| C3. `pinned_at` is described as an enforced cutoff | Substantive | `tools/agent-isolation/pinned-versions.toml:42` | 1 |
| C4. Adopter example and layer count drift | Substantive | `secure-agent-setup.md:177` | 1 |
| T1. zsh launch fails and sourced Bash replaces the caller | Substantive | `tools/agent-isolation/claude-iso.sh:79` | 2 |
| T2. Pinned installation and runtime enforcement lack evidence | Substantive | `secure-agent-setup.md:104` | 2 |
| T3. Older release is labeled an upgrade | Substantive | `tools/agent-isolation/check-tool-updates.sh:160` | 2 |
| T4. Scheduled checker conflicts with the documented environment | Substantive | `secure-agent-setup.md:161` | 2 |
| T5. Local-settings ignore check has no remedy | Substantive | `secure-agent-setup.md:303` | 2 |
| B1. Cooldown and environment boundaries lack tests | Substantive | `tools/agent-isolation/check-tool-updates.sh:53` | 3 |
| B2. Existing settings and credential paths are untested | Substantive | `secure-agent-setup.md:289` | 3 |
| Setup instruction applies to work without private data | Substantive | `AGENTS.md:312` | 3 |
| L1. No behavioral job covers the new tools | Substantive | `.github/workflows/tests.yml:36` | 3a |
| N1. Scheduler cross-reference depends on a step number | Substantive | `secure-agent-setup.md:174` | 4 |
| F1. Verification conflates empty output with denial | Substantive | `secure-agent-setup.md:309` | 5 |
| F2. Checker diagnostics lose failure cause or status | Substantive | `tools/agent-isolation/check-tool-updates.sh:150` | 5 |
| S1. Adopter guidance omits the upstream checkout | Substantive | `secure-agent-setup.md:294` | 7 |
| S2. Onboarding and the directory map omit the setup | Substantive | `new-members-onboarding.md:176`, `CONTRIBUTING.md:91` | 7 |

Both drift-script modes ran and returned no entries because the parser supports JVM sources only, so shell comments were reviewed manually. The supplied skills had no page- or shell-comment-specific authoring skill, and the offline, read-only environment left the upstream references, full `prek` gate, package installs, and pinned Claude Code enforcement unverified.
