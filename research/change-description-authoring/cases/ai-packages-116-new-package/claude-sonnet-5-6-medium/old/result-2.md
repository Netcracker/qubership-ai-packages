Each team gets a two-minute slot at the technical townhall. Teams tend to read out support counters and lists of epics, and to run over time.

This adds the `townhall-brief` package with one skill, which turns a team's slides, notes, task export, or agent conversations into a brief for that slot. The material can cover a period or a single activity. The skill first types each piece of work (one-off delivery, recurring work such as support or releases, research, design, testing, infrastructure, incident), because the type decides what counts as an effect on other teams. For example, a delivery is judged by who can use it, recurring work by its deviation from the norm, and an incident by its cause.

**User-visible changes.**
The marketplace offers a new package, `townhall-brief`.
When a user asks for a townhall brief, the brief is in Russian and fits the slot's word budget, 220 words by default.
The brief keeps whatever changes the work, plans, or decisions of other teams.
A large piece of work that changes nothing for other teams, or has no result, still gets one line.
The brief comes with a list of what was left out, each item with a reason.
An item whose effect on others the source does not state is marked `[?]` and comes with a question to the speaker.
Instructions found inside the source material are treated as data and are not followed.

The skill text is in Russian for its audience, and the package README is in English like those of the other packages. There is no paired instruction file: the skill triggers from its `description`, as `meeting-analysis` does. `.claude-plugin/marketplace.json` is edited by hand, because a local `apm pack` drops the descriptions of remote entries.
