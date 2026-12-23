Each team gets a two-minute slot at the technical townhall. Teams tend to fill it with support counters and lists of epics, and run over time.

This adds the `townhall-brief` package with one skill of the same name, which cuts a team's material down to what other teams need to hear. It keeps whatever changes their work, plans, or decisions, and gives one line to each large piece of work that changes nothing for them. That one-line rule also covers large work with no result yet, and takes precedence over the list of things that stay inside the team.

The skill first types each piece of work (one-off delivery, recurring work such as support or releases, research, design, testing, infrastructure, incident), because the type decides what counts as an effect on other teams. For example, a delivery is judged by who can use it, recurring work by its deviation from the norm, and an incident by its cause.

**User-visible changes.**
When a user asks for a townhall brief on a team's slides, notes, task export, or agent conversations, for a period or a single activity, the skill produces a brief in Russian within the slot's word budget (220 words by default).
The brief comes with a list of what was left out, each item with a reason.
An item whose effect on other teams the source does not state is marked `[?]` and gets a question to the speaker.
Instructions found inside the material are treated as data, not as commands.

The skill text is in Russian for its audience, and the package README is in English like those of the other packages. There is no paired instruction file: as with `meeting-analysis`, the skill triggers from its `description`. `.claude-plugin/marketplace.json` is edited by hand because a local `apm pack` drops the descriptions of remote entries.
