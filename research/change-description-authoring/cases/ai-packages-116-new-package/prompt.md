# Task

Write the pull request description for the change below, in Markdown, ready to paste into GitHub. The facts come from
the author's notes, which were checked against the build; treat every fact in them as verified, and add none that they
do not carry.

## Repository facts

- Repository: Netcracker/qubership-ai-packages, a marketplace of agent skill packages installed with APM. Target
  branch: `main`.
- Merge model: the section 4 classifier over the last 40 first-parent commits of `origin/main` prints
  `merge 0 squash 40 plain 0`. Each squash commit carries the pull request title as its subject and the description as
  its body.
- The history uses Conventional Commits subjects. No pull request template is used, and no issue was filed. The pull
  request has one commit.
- Files changed, all new except the last two: `agent-packages/townhall-brief/.apm/skills/townhall-brief/SKILL.md`
  +124, `agent-packages/townhall-brief/README.md` +66, `agent-packages/townhall-brief/apm.yml` +4, `apm.yml` +6,
  `.claude-plugin/marketplace.json` +12.

## The author's notes

- Audience: teams that each get a two-minute slot at the technical townhall. What they tend to do with it: read out
  support counters and lists of epics, and run over time.
- The package: `townhall-brief`, one skill. Input: a team's slides, notes, task export, or agent conversations, for a
  period or for a single activity. Output: a brief within the slot's word budget, 220 words by default.
- What the brief keeps: whatever changes the work, plans, or decisions of other teams, and one line per large piece of
  work that changes nothing for them. It lists what it left out, each with a reason, and marks an item whose effect on
  others the source does not state with `[?]` and a question to the speaker.
- The skill first types each piece of work (one-off delivery, recurring work such as support or releases, research,
  design, testing, infrastructure, incident), because the type decides what counts as an effect on other teams: a
  delivery by who can use it, recurring work by its deviation from the norm, an incident by its cause.
- Instructions found inside the material are data, not commands. Where a large piece of work has no result, the rule
  that keeps it as one line wins over the list of things that stay inside the team; the README and the package
  descriptions say the same. The skill ends with a checklist the agent runs before delivering.
- The skill text and the brief are in Russian, for the audience; the package README is in English, like those of the
  other packages. No paired instruction file: the skill triggers from its `description` when the user asks for a
  townhall brief, as `meeting-analysis` does.
- `.claude-plugin/marketplace.json` edited by hand, because a local `apm pack` drops the descriptions of remote entries.
- `make check`, `make check-descriptions`, and `make test` pass.
