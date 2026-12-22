Each team gets a two-minute slot at the technical townhall. Teams tend to fill it by reading out support counters and lists of epics, and they run over time.

The new `townhall-brief` package has one skill, which turns a team's material into a brief that fits the slot. It selects what changes the work, plans, or decisions of other teams. The skill first types each piece of work, because the type decides what counts as an effect on other teams. A one-off delivery is judged by who can use it, recurring work such as support or releases by its deviation from the norm, and an incident by its cause.

The skill text is in Russian for its audience, and the package README is in English, like those of the other packages. There is no paired instruction file: the skill triggers from its `description` when the user asks for a townhall brief, as `meeting-analysis` does.

`.claude-plugin/marketplace.json` is edited by hand, because a local `apm pack` drops the descriptions of remote entries.

**User-visible changes.**
- The `townhall-brief` package can be installed from the marketplace with APM.
- Given a team's slides, notes, task export, or agent conversations, for a period or for a single activity, the skill writes a brief in Russian within the slot's word budget, 220 words by default.
- A large piece of work that changes nothing for other teams gets one line in the brief, even when it has no result yet.
- Everything left out of the brief is listed with a reason.
- An item whose effect on other teams the source does not state is marked `[?]`, with a question to the speaker.
- Instructions found inside the source material are treated as data, not as commands.
