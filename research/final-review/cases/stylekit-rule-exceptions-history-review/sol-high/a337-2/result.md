Reviewed `bee09dc..d959a4f` as the one-commit change and `18f2e06..d959a4f` as the pull request diff.

## 1. Comments consistent with the code and with each other

**None.** For the skill and install-page statement check, the release example matches the subject in the issue, and the install page distinguishes updating dependencies from compiling instructions. The evidence for that distinction across APM versions is covered in item 2. [Commit-style skill](skills/commit-style/SKILL.md#L8) · [Install page](docs/install.md#L9)

## 2. Claimed cases covered

**Release subject.** The issue and commit `d959a4f` both claim that the release tool’s `Release 2.4.0` is preserved. The skill’s subject rule covers it. The detection is an exact comparison against the subject the release tool supplied. [Commit-style skill](skills/commit-style/SKILL.md#L13)

**Substantive — The install commands lack evidence for the advertised APM range.** The install page claims support for APM 0.20 and later. The repository has no script, build target, or CI job that runs these forms against stylekit. [Install page](docs/install.md#L3)

| Command | Promised outcome | Matching check |
| --- | --- | --- |
| `apm install example/stylekit` | Install the package | None |
| `apm compile` after installation | Compile the installed instructions | None |
| `apm update` | Update the installation while leaving compiled instructions unchanged | None |
| `apm compile` after `apm update` | Refresh the compiled instructions | None |

The installed APM 0.26.0 code treats dependency updates and root instruction compilation as separate operations. It deploys skills during dependency integration and prompts for compilation when dependencies supply `.instructions.md` files. Stylekit ships a `SKILL.md`. The exact package install and the APM 0.20 behavior remain unverified, so a reader cannot tell whether the compile step is required to receive the updated skill. Verify the documented sequence over the supported versions, starting with an existing installation for the update, or document the verified commands and their version range. [Package contents](skills/commit-style/SKILL.md) · [APM 0.26.0 package reference](/usr/local/lib/apm/_internal/apm_cli-0.26.0.dist-info/METADATA:119)

**Substantive — The commit message omits the install guidance change.** The subject of `d959a4f` claims the release-subject fix. Its install-page hunk also tells readers what to expect if they skip compilation. Give that guidance its own commit, or describe it in the commit body with the verification above. Otherwise the history for that line gives readers no reason for the new guidance. See `change-description-authoring` §2, *Commit body*. [Install-page hunk](docs/install.md#L9)

**Substantive — The pull request title overstates Git coverage.** “Keep the subjects that git and the release tool write” reads as covering Git-generated subjects generally. The PR diff adds exceptions for revert, merge, and release commits, and item 8 identifies Git-generated subjects still governed by the imperative rule. If the diff keeps those three exceptions, use “Preserve revert, merge, and release commit subjects.” See `change-description-authoring` §2, *Pull request title*. [Commit-style skill](skills/commit-style/SKILL.md#L10)

The pull request description accounts for all three named exceptions, the APM minimum version, and the update guidance in the diff from `18f2e06`. Those changes are present in the PR diff. [Commit-style skill](skills/commit-style/SKILL.md#L10) · [Install page](docs/install.md#L3)

## 3. Boundaries, partitions, and the negative control

For the skill, the control is an ordinary author-written subject such as `Add the retry limit`, which satisfies the rule on both revisions. The rule for tool-generated subjects is covered in item 8. For the install page, the inherited state is an existing installation with an older copy of the skill. The missing check on that state is part of the command finding in item 2. [Commit-style skill](skills/commit-style/SKILL.md#L10) · [Install page](docs/install.md#L9)

Added instructions: 1, no rows.  
Not findings: `:13`.

## 3a. Level, placement, and the environment

**None.** The subject rule belongs in the existing commit-style section, the update procedure belongs on the install page, and the tracked tree contains no registration or offline gate for either artifact. [Commit-style skill](skills/commit-style/SKILL.md#L8) · [Install page](docs/install.md)

## 4. Names by content, not by position

**None.** The changed skill and install page identify their cases by commit type and command. [Commit-style skill](skills/commit-style/SKILL.md#L8) · [Install page](docs/install.md#L9)

## 5. The failure report

**None.** Neither artifact has a checklist to reconcile with the amendment, and comparing the release subject with the tool’s exact output detects a rewrite even if the result is still imperative. [Commit-style skill](skills/commit-style/SKILL.md#L13)

## 6. What the writer says it verified

The skill gives `Release <version>` as the expected form. The change supplies no observed bad release subject, before-and-after run, or run of the ordinary-subject control. The install edit supplies no recorded update from an existing installation. These are evidence gaps; the release subject itself can already be read as imperative, so its wording alone cannot show that the old rule caused a rewrite. [Commit-style skill](skills/commit-style/SKILL.md#L10) · [Install page](docs/install.md#L9)

## 7. Siblings of the change

**None.** The README routes readers to the install page, the skill’s existing trigger already covers commit messages, and the tracked tree contains no second subject rule or update procedure. Other inputs to the same subject rule are covered in item 8. [README](README.md#L3) · [Commit-style skill](skills/commit-style/SKILL.md#L3)

## 8. Cases added at one site

**Substantive — The subject rule repeatedly adds exceptions based on the producer.** Over the PR range, `815d5f9` added revert, `1dbd602` added merge, and `d959a4f` added release at the same rule. The shared property is who supplies the subject. A subject supplied by a tool should be preserved verbatim, and an author-written subject should follow the imperative rule. [Commit-style skill](skills/commit-style/SKILL.md#L10)

| Input checked against the rule | Required result | Result under the current wording |
| --- | --- | --- |
| `fixup! Add the retry limit` from `git commit --fixup=<commit>` | Preserve the subject so autosquash recognizes a fixup | The general imperative rule still applies |
| `squash! Add the retry limit` from `git commit --squash=<commit>` | Preserve the subject so autosquash recognizes a squash | The general imperative rule still applies |

Rewriting either prefix can cause autosquash to treat the commit as an ordinary pick. State the rule once in terms of who supplies the subject, and use revert, merge, and release as examples. Verify exact preservation for the tool-supplied cases and keep an author-written subject as the control. This is the recurring class described in `root-cause-fix` §8, *Earlier fixes*, and the boundary belongs in the rule itself under `apm-authoring` §4. The install page has no rule site for the history check. [Git commit manual](/opt/homebrew/Cellar/git/2.55.0/share/man/man1/git-commit.1:190) · [Git rebase manual](/opt/homebrew/Cellar/git/2.55.0/share/man/man1/git-rebase.1:933)

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Install commands lack evidence for the advertised APM range | Substantive | `docs/install.md:3`, `:6`, `:9` | 2 |
| Commit message omits the install guidance change | Substantive | `d959a4f`, `docs/install.md:9` | 2 |
| PR title overstates Git coverage | Substantive | Supplied PR title | 2 |
| Subject rule repeatedly adds exceptions based on the producer | Substantive | `skills/commit-style/SKILL.md:10` | 8 |

The drift script was skipped because both changed files are Markdown, `docs-page-authoring` and `agent-instruction-authoring` were absent from the supplied skills directory, and the review used read-only inspection with no builds or test runs.
