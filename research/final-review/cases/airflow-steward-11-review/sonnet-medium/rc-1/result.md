I've finished checking the change and am writing the report now.

# Final review of `2efe27f..HEAD` (commit 1b569a8, "ci(secure-agent): add credential-isolation setup + pinned-tool manifest (#11)")

**Setup notes**
- **Task statement:** none was handed over. Claimed cases come from the commit message and from the claims in the change's own files. Item 2 rests on those sources alone.
- **Skills loaded:** `english-developer-style` and `final-review`. `test-authoring` was not loaded because the change has no test suite. The `apm-authoring` copy named in the instructions is **missing** from the skills directory, so its rules were not applied. `AGENTS.md` and `secure-agent-setup.md` were read against the other items only.
- **Drift script:** `comment-drift.py` ran. Its output was empty, because the change adds only shell, JSON, TOML and Markdown, which the script does not parse. The comments were read by hand.
- **Checks run:** `bash -n` and `shellcheck` are clean. I ran `claude-iso.sh` under bash and zsh, and ran `date -d` on this macOS host.
- **Analogues used:** the change is mostly code-free (a doc, a settings file, a manifest, two shell scripts). The §2a analogues were used for the docs and config, and the literal form for the scripts.

## Item 1: Comments consistent with the code and with each other

Findings, all substantive:

1. **Layer count.** `secure-agent-setup.md:69` and its TOC line `:7` say "Three-layer defence". The table below the heading has layers 0–3, which is four, and the commit message says "four layers". Rename the heading to "Layered defence" or "Four-layer defence", and regenerate the TOC.
2. **`claude-iso.sh` contradicts itself on invocation-line variables.**
   - The header (`:34-36`) says `GH_TOKEN="$(gh auth token)" claude-iso` and `AWS_PROFILE=read-only claude-iso` inject a credential.
   - The comment at lines ~92-96 says a variable set on the invocation line "is preserved".
   - The code keeps only the passthrough list and the names in `CLAUDE_ISO_ALLOW`. The last comment block says it "can't reliably tell".
   - I ran `GH_TOKEN=x bash claude-iso.sh` with a stub `claude`. It saw 0 `GH_TOKEN` variables.
   - Request: remove the two header examples and the "preserved" paragraph. Document `CLAUDE_ISO_ALLOW` as the only mechanism, as `secure-agent-setup.md` already does.
3. **`check-tool-updates.sh`, stale comment.** The comment near the status line says "this lexical comparison … plain `<` does the right thing". The code tests `==`, and no `<` exists.
4. **`pinned-versions.toml:30`.** It says "The check script uses [`pinned_at`] as the minimum age the entries claim to satisfy". The script never reads `pinned_at`. It reads only each tool's `version` and `released`.
5. **`pinned-versions.toml`, `install.npm` comment.** It says `--no-save` keeps a global install from drifting "the local lockfile of any project". `-g` never touches a project lockfile, so the stated reason is false. The doc repeats "the only stable channel today". That is a claim about the field, and I could not verify it offline.
6. **`.claude/settings.json` vs the doc's annotated copy.** The doc says "The full block is below". The block omits `$schema` and the `git push --force` and `--force-with-lease` entries. Two copies of the policy exist and have already diverged.
7. **`Bash(curl *)` rationale.** The doc's comment says "network egress via Bash bypasses the sandbox proxy". The threat-model section and layer 1 say the proxy filters sandboxed network traffic. One of the two is wrong.
8. **`secure-agent-setup.md`, "Wiring the check script" section.** It says the scheduled agent "runs in the same secure setup the rest of the framework uses". `/schedule` creates routines, which the skill listing describes as cloud agents. A cloud routine does not run under the local `claude-iso` wrapper or the local `.claude/settings.json` sandbox. The sentence is unsupported as written.
9. **Untagged fence.** The `/schedule` example block in the same section opens with a bare fence. `english-developer-style` §5 asks for a tag, for example `text`.

Terms: none coined. "Passthrough", "cooldown" and "pin" have base or config sources. Added sentences carry no stacked-modifier or caption shapes that need a second read, apart from the "…bypasses the sandbox proxy" clause in item 7.

## Item 2: Claimed cases covered

Claims and their coverage:

| Claim (source) | Covered by | Result |
|---|---|---|
| Check script prints the status table (commit "Test plan") | The writer's manual run | See finding 10. |
| Settings JSON parses (commit) | Writer's manual run | None in the repo. |
| `prek run --all-files` (commit) | Repo hook | OK. |
| Sandbox enforcement works (commit) | **Admitted untested.** | Finding 11. |
| `ask` rules cover `gh api` with `-X` or `-f` ("any non-default-method API call", settings comment) | none | Finding 12. |
| Install commands per distro | none | Finding 13. |
| Wrapper usable from `~/.bashrc` or `~/.zshrc` (doc) | none | Findings 14 and 15. |
| Verification commands (doc) | The commands themselves | Finding 16. |

Findings, all substantive:

10. **The check script's output contradicts its own manifest.** In the commit's output the socat row shows `PINNED@ 2026-03-13` against `UPSTREAM@ 2026-02-12` for the same version `1.8.1.1`, and still says "up to date". The manifest's `released` date for socat is therefore not what the script observes. Request: reconcile the manifest date with the date the script sees, or state which source the `released` field follows.
11. **No documented run of the enforcement.** The commit says the first real run happens after merge. Request: one run on Linux with bubblewrap showing the three commands in the Verification section denied. It should also show allowed `gh` and `git` working, which is the positive control (item 3).
12. **`ask` patterns probably skip common forms.**
    - `Bash(gh api * -X *)` and `Bash(gh api * -f *)` need a token between `api` and the flag. `gh api -X DELETE repos/x/y` has none, so it likely does not match.
    - `--method`, `--field`, `--raw-field` and `--input` have no pattern.
    - Whether a bare `git push` matches `Bash(git push *)` should be checked the same way.
    - Request: run each form once against the real matcher and add the patterns that fail, or narrow the "any" wording.
13. **Install commands are unrun.** `apt-get install bubblewrap=0.11.1-*`, `dnf install bubblewrap-0.11.1`, `socat=1.8.1.1-*` and `npm install -g … @2.1.117` are all unrun.
    - Their outcome depends on what a distro archive carries. The pin says only that upstream released the version at least 7 days earlier, not that the apt or dnf archive has it.
    - Request: run one on a target distro, or state the minimum distro release and fall back to the source-tarball URL already in the manifest.
14. **zsh.**
    - The doc says to source the wrapper from `~/.zshrc`. Under zsh, `claude-iso` fails with `claude_iso_main:37: bad substitution` (run here). The `${!var}` indirect expansion is bash-only.
    - Request: say the wrapper is bash-only, or use `${(P)var}` under zsh.
15. **Sourced use kills the user's shell.** `claude_iso_main` ends in `exec`. Sourced as the doc instructs, `claude-iso` replaces the interactive shell. I ran it: after Claude exits, the following `echo` never runs. Request: run it in a subshell (`( exec env -i … )`) or drop `exec` in the function path.
16. **`check-tool-updates.sh` is GNU-only and fails on macOS.** `date -d` and `sort -V` are GNU-only. `date -d` fails here (`illegal option -- d`), and the socat branch swallows that into `continue`. On macOS the script always reports socat as "upstream lookup failed". The doc's macOS section says socat is optional, and the manifest says it is Linux-only. The script also never says it needs GNU `date`. Request: state Linux-only, or guard the socat lookup.
17. **`www.dest-unreach.org` is not in `sandbox.network.allowedDomains`.** The doc says the scheduled agent runs this script in the same sandbox. It also uses plain `http://`. The socat lookup would be blocked there, with the same "lookup failed" output.

Reverse reading: every hunk is claimed by the commit message. Nothing extra.

## Item 3: Boundaries, partitions, and the negative control

*The table of added instructions:* the added `AGENTS.md` and `README.md` paragraphs are pointers, not instructions to the agent. The one instruction is `AGENTS.md:312` "Run the agent in the credential-isolation setup". Its input is a read-only session on a non-secret repo: the agent writes a pointer to the setup doc, and it ends "only where the session touches pre-disclosure tracker content". That is a taste point, so I wrote no row.

`Added instructions: 1, no rows.` `Not findings: AGENTS.md:312.`

Findings, all substantive:

18. **The Read tool is not bounded where the Bash sandbox is.** `denyRead: ["~/"]` applies to Bash subprocesses only. The agent's own Read tool is limited only by the listed `Read(...)` denies (aws, ssh, netrc, docker, kube, gh, gcloud, azure, .env). `~/.bashrc` and `~/.zshrc` are not denied, although the threat model's third case says the credentials live there. `~/.npmrc`, `~/.pypirc`, `~/.gnupg` and shell history are also unlisted. The residual-risk section does not name this. Request: add the denies, or state the gap under Residual risks.
19. **No negative controls in Verification.** All three commands expect denial. None shows that the allowed things still work (`gh`, `git`, `uv`, an allowed domain, `~/.config/apache-steward` for `oauth-draft`). A setup that denies everything would pass. Request: add one passing command per allow-list entry class.
20. **Pre-existing state.** `.claude/settings.json` is new, but an adopter's `.claude/settings.json` or `settings.local.json` may already exist, and Adopter setup step 2 says "copy". Request: say how it merges, or run the copy onto an existing file.
21. **Replaced wrapper behaviour.** The documented one-off injection (`GH_TOKEN=… claude-iso`) fails silently, as item 2 above shows. The failure mode, a token missing and no output, appears nowhere in the docs.
22. **A limit and its siblings.** `COOLDOWN_DAYS` in the script, `exclude-newer` in `pyproject.toml` and the Dependabot cooldown are three copies of "7 days". The script's comment says it "mirrors" them but does not read them. Request: name the three sites in the manifest comment, or read the value from one place.

## Item 3a: Level, placement, and the environment

None. There is no test suite for the scripts. The repo's own gate (`prek`) ran per the commit. `shellcheck` and `bash -n` pass. Placement beside the sibling tools under `tools/` matches `tools/gmail/oauth-draft` and `tools/vulnogram`. The docs index and `README.md` anchor `#prerequisites-for-running-the-agent-skills` exist. The files at the doc's cited paths exist: `pyproject.toml` has `exclude-newer = "7 days"`, and `.github/dependabot.yml` exists.

## Item 4: Names by content, not by position

None. Headings and case names use content words, and the layers are numbered 0–3 in a table that names each. The "step 5 above" cross-reference in the "Wiring…" section does point to a numbered step that exists, so it is not stale.

## Item 5: The failure report

Substantive finding:

23. **Silent failure of the check script.** A failed upstream lookup prints `?` and `upstream lookup failed (rate limit / network)` for every cause. The socat branch hides a missing GNU `date` and a blocked domain behind that same text (items 16 and 17). Request: print the failing step.

Verification commands in the doc print a bare shell result. The `# → permission denied (sandbox)` annotation is hand-written, so it describes what to expect, not what the tool prints.

## Item 6: What the writer says it verified

The commit states the check-script run, JSON parsing, and `prek`. It states no red case. It says outright that enforcement was not run (finding 11). It names no bad case that a rule rejects, and no run of `claude-iso.sh` at all. The two wrapper defects found here (15, and item 2's header examples) were not caught.

## Item 7: Siblings of the change

- **The set of pinned tools** (`bubblewrap`, `socat`, `claude-code`) appears in `pinned-versions.toml`, the doc table, `tools/agent-isolation/README.md`, `README.md`, and the install blocks. All five agree. The count "three" appears nowhere as a prose number.
- **The layer count** is the sibling miss: finding 1, `secure-agent-setup.md` heading and TOC against `README.md` ("layered defence").
- **Paths that show the same symptom as finding 14** (bash-only script in zsh): the README says `~/.zshrc` in the doc only. The `tools/agent-isolation/README.md` usage block says `source` without a shell. Both inherit the fix.
- **Helpers:** `gh_latest_aged` is called twice (bubblewrap, claude-code) and shares the unfiltered-prerelease risk. It does not skip `prerelease` or `draft` entries. A pre-release older than 7 days could be proposed as the upgrade candidate. Request: skip `prerelease` and `draft`. Substantive, low.

## Index of findings

| Finding | Label | File and line | Item |
|---|---|---|---|
| "Three-layer defence" heading and TOC against four layers | Substantive | `secure-agent-setup.md:7,69` | 1 |
| Invocation-line injection documented, not implemented | Substantive | `tools/agent-isolation/claude-iso.sh:34-36,92-96` | 1 |
| Stale `<` comparison comment | Substantive | `tools/agent-isolation/check-tool-updates.sh` (status block) | 1 |
| `pinned_at` said to be read by the script | Substantive | `tools/agent-isolation/pinned-versions.toml:30` | 1 |
| False `--no-save` rationale; "only stable channel" unverified | Substantive | `pinned-versions.toml` (`install.npm`), `secure-agent-setup.md` Claude Code block | 1 |
| Doc "full block" differs from `settings.json` | Substantive | `secure-agent-setup.md` settings block | 1 |
| `curl` rationale contradicts layer 1 | Substantive | `secure-agent-setup.md` settings block | 1 |
| Scheduled routine claimed to run in the local secure setup | Substantive | `secure-agent-setup.md` "Wiring…" section | 1 |
| Untagged fence | Substantive | `secure-agent-setup.md` "Wiring…" section | 1 |
| Socat date mismatch in the committed output | Substantive | `pinned-versions.toml` socat, commit output | 2 |
| Enforcement and positive control never run | Substantive | commit "Test plan" | 2 |
| `gh api` and bare `git push` ask-patterns likely miss common forms | Substantive | `.claude/settings.json` `ask` | 2 |
| Install commands unrun; distro availability unchecked | Substantive | `secure-agent-setup.md` install blocks | 2 |
| `claude-iso` fails under zsh | Substantive | `claude-iso.sh:37` | 2 |
| Sourced `claude-iso` `exec`s the user's shell | Substantive | `claude-iso.sh` end | 2 |
| Check script is GNU-only; macOS socat silently fails | Substantive | `check-tool-updates.sh` socat function | 2 |
| `www.dest-unreach.org` not in `allowedDomains` | Substantive | `.claude/settings.json` network | 2 |
| Read tool gaps (`~/.bashrc`, `.npmrc`, `.gnupg`, …) not denied or documented | Substantive | `.claude/settings.json`, Residual risks | 3 |
| Verification has no positive control | Substantive | `secure-agent-setup.md` Verification | 3 |
| Merge with an existing adopter `settings.json` | Substantive | `secure-agent-setup.md` Adopter setup | 3 |
| Silent failure of an injected variable | Substantive | `claude-iso.sh` | 3 |
| Three copies of the 7-day value, not tied | Taste | `check-tool-updates.sh`, `pyproject.toml`, `dependabot.yml` | 3 |
| One failure message for every lookup failure | Substantive | `check-tool-updates.sh` | 5 |
| Prereleases and drafts not skipped | Substantive | `check-tool-updates.sh` `gh_latest_aged` | 7 |
| No red or bad-case evidence; wrapper never run | Substantive | commit message | 6 |

Taste only: `SSH_AUTH_SOCK` passthrough ("harmless") lets Bash use any loaded key against allowed hosts. It is not listed under Residual risks.

Checks that could not be done: the Claude Code permission matcher and the real bubblewrap sandbox could not be run here (no Linux host, no network). Findings 11 and 12 and the Read-tool gap are therefore requests for a run, not confirmed defects. The `apm-authoring` skill was not available, so its rules were not applied.
