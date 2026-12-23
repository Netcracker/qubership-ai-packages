Each team gets a two-minute slot at the technical townhall. Teams tend to fill it by reading out support counters and lists of epics, and they run over time.

Add the `townhall-brief` package, whose one skill turns a team's raw material into a brief that fits the slot. The brief keeps whatever changes the work, plans, or decisions of other teams, and one line per large piece of work that changes nothing for them. That line stays even when the work has no result: this rule takes precedence over the list of things that stay inside the team.

The skill types each piece of work before selecting anything, because the type decides what counts as an effect on other teams. A delivery is judged by who can use it, recurring work such as support or releases by its deviation from the norm, and an incident by its cause.

The skill text is in Russian, for the townhall audience, and the README is in English, like those of the other packages. The package has no paired instruction file, because the skill triggers from its `description`, as `meeting-analysis` does. `.claude-plugin/marketplace.json` is edited by hand, because a local `apm pack` drops the descriptions of remote entries.

**User-visible changes.**
- The marketplace offers a new package, `townhall-brief`, whose skill triggers when the user asks for a townhall brief.
- Given a team's slides, notes, task export, or agent conversations, for a period or a single activity, the skill produces a brief in Russian within the slot's word budget, 220 words by default.
- The skill lists each item it left out of the brief, with the reason.
- When the source does not state an item's effect on other teams, the skill marks the item with `[?]` and adds a question to the speaker.
- Instructions found inside the source material are treated as data, not as commands.
