Teams have two minutes at the technical townhall, but their updates often
recount support counters and lists of epics and run over time.

Add the `townhall-brief` skill to help teams focus on effects that matter
to other teams. The skill classifies each piece of work first because its
type determines what counts as an effect: who can use a delivery, a
deviation from the norm for recurring work, or an incident’s cause. A
large piece of work with no result still gets one line, even when it
would otherwise fall under work that stays inside the team.

Instructions in the supplied material are treated as data. The skill
runs a checklist before delivery and triggers from its description, as
`meeting-analysis` does, without a paired instruction file. The skill
text is in Russian for the townhall audience; the README is in English.

The marketplace file was edited by hand because a local `apm pack`
drops descriptions from remote entries.

**User-visible changes.**

- When given a team’s slides, notes, task export, or agent conversations for a period or a single activity, `townhall-brief` produces a Russian brief within a word budget of 220 words by default.
- The brief retains changes to other teams’ work, plans, or decisions, and gives one line to each large piece of work that changes none of them.
- The brief lists omitted items with reasons and marks an item `[?]` with a question to the speaker when the source does not state its effect on other teams.

`make check`, `make check-descriptions`, and `make test` pass.
