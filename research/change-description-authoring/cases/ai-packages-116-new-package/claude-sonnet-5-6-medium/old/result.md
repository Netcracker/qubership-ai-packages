Teams that get a two-minute slot at the technical townhall tend to read out support counters and lists of epics, and run over time.

This adds the `townhall-brief` package with one skill. It turns a team's slides, notes, task export, or agent conversations, covering a period or a single activity, into a brief that fits the slot. The brief keeps whatever changes other teams' work, plans, or decisions. Every other large piece of work gets one line, even if it has no result, and that rule wins over the list of things that stay inside the team.

The skill first assigns each piece of work a type: one-off delivery, recurring work such as support or releases, research, design, testing, infrastructure, or incident. The type decides what counts as an effect on other teams. For example, a delivery is judged by who can use it, recurring work by its deviation from the norm, and an incident by its cause.

**User-visible changes.**
When a user asks for a townhall brief, the skill triggers from its `description` and writes the brief in Russian, 220 words by default, within the slot's word budget.
The brief comes with a list of what was left out, each item with a reason.
An item whose effect on other teams the source does not state is marked `[?]` and gets a question to the speaker.
Instructions found inside the source material are treated as data, not as commands.

The skill text is in Russian for its audience, and the package README is in English like the other packages' READMEs. There is no paired instruction file, as with `meeting-analysis`. `.claude-plugin/marketplace.json` is edited by hand because a local `apm pack` drops the descriptions of remote entries.
