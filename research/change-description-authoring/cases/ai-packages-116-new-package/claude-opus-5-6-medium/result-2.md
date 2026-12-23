Each team gets a two-minute slot at the technical townhall. Speakers tend to spend it reading out support counters and lists of epics, and they run over time. Other teams then have to work out for themselves what affects them.

The new `townhall-brief` package adds one skill that turns a team's slides, notes, task export, or agent conversations into a brief for that slot. The material can cover a period or a single activity. The brief keeps whatever changes the work, plans, or decisions of other teams.

The skill first assigns a type to each piece of work, because the type decides what counts as an effect on other teams. A delivery is judged by who can use it, recurring work such as support or releases by its deviation from the norm, and an incident by its cause. The other types are research, design, testing, and infrastructure.

A large piece of work that changes nothing for other teams still gets one line. This rule takes precedence over the list of things that stay inside the team, so large work with no result is not dropped.

The skill text is in Russian, for the townhall audience, and the package README is in English, like those of the other packages. The package has no paired instruction file: as with `meeting-analysis`, the skill triggers from its `description`.

`.claude-plugin/marketplace.json` is edited by hand because a local `apm pack` drops the descriptions of remote entries.

**User-visible changes.**
When the user asks for a townhall brief, the skill produces one in Russian within the slot's word budget, 220 words by default.
When the skill leaves an item out of the brief, it lists the item with the reason.
When the source does not state how an item affects other teams, the skill marks the item with `[?]` and adds a question to the speaker.
When the source material contains instructions, the skill treats them as data and does not follow them.
