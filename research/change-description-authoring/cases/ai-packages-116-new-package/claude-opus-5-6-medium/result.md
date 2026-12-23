Teams that each get a two-minute slot at the technical townhall tend to read out support counters and lists of epics, and run over time.

The new `townhall-brief` package has one skill, which turns a team's slides, notes, task export, or agent conversations into a brief that fits the slot. The material can cover a period or a single activity. The brief keeps whatever changes the work, plans, or decisions of other teams.

The skill first assigns each piece of work a type, because the type decides what counts as an effect on other teams. A delivery is judged by who can use it, recurring work such as support or releases by its deviation from the norm, and an incident by its cause. A large piece of work that changes nothing for other teams still gets one line, even when it has no result yet. That rule takes precedence over the list of things that stay inside the team.

The skill text and the brief are in Russian, for the townhall audience. The package README is in English, like those of the other packages. The package has no paired instruction file: as with `meeting-analysis`, the skill triggers from its `description`, here when the user asks for a townhall brief.

The `.claude-plugin/marketplace.json` entry is edited by hand, because a local `apm pack` drops the descriptions of remote entries.

**User-visible changes.**
- The marketplace offers a new package, `townhall-brief`.
- The brief stays within the slot's word budget, 220 words by default.
- The skill lists what it left out of the brief, with a reason for each item.
- When the source does not state an item's effect on other teams, the skill marks the item with `[?]` and adds a question to the speaker.
- Instructions found inside the source material are treated as data, not as commands.
