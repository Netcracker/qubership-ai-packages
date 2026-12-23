At the technical townhall each team gets a two-minute slot, and teams tend to read out support counters and lists of epics, and run over time.

This adds the `townhall-brief` package with one skill. It turns a team's slides, notes, task export, or agent conversations, for a period or for a single activity, into a brief that fits the slot. The brief keeps whatever changes the work, plans, or decisions of other teams.

The skill first types each piece of work (one-off delivery, recurring work such as support or releases, research, design, testing, infrastructure, incident), because the type decides what counts as an effect on other teams. For example, a delivery counts by who can use it, recurring work by its deviation from the norm, and an incident by its cause.

The skill text and the brief are in Russian for the audience, and the package README is in English like those of the other packages. There is no paired instruction file: as with `meeting-analysis`, the skill triggers from its `description` when the user asks for a townhall brief. `.claude-plugin/marketplace.json` is edited by hand because a local `apm pack` drops the descriptions of remote entries.

**User-visible changes.**
A townhall brief fits the slot's word budget, 220 words by default.
Each large piece of work that changes nothing for other teams gets one line, including work with no result, even where it would otherwise count as internal to the team.
The brief lists what it left out, each item with a reason.
An item whose effect on other teams the source does not state is marked `[?]` and comes with a question to the speaker.
Instructions found inside the source material are treated as data, not as commands.
