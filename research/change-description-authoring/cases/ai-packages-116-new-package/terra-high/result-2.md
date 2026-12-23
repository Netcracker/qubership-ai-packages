Teams have two minutes each at the technical townhall, but often read out support counters and lists of epics and run over time.

Add `townhall-brief`, an APM package with one skill that selects material by its effect on other teams. The skill first classifies each piece of work because the relevant effect depends on its type: who can use a delivery, how recurring work deviates from the norm, or the cause of an incident. Instructions in the source material are treated as data. The agent runs the skill’s checklist before delivering the brief.

The skill triggers from its `description`, as `meeting-analysis` does, without a paired instruction file. The skill text and brief are in Russian for the audience; the README is in English, like those of the other packages. The marketplace JSON is edited by hand because local `apm pack` drops descriptions of remote entries.

**User-visible changes.**

When given slides, notes, a task export, or agent conversations for a period or a single activity, `townhall-brief` produces a Russian brief within the slot’s word budget, defaulting to 220 words.

The brief keeps work that changes other teams’ work, plans, or decisions, and gives one line to each large piece of work that changes nothing for them. This one-line rule also applies when a large piece has no result.

The brief lists omitted items with reasons and marks an item whose effect on others is unstated with `[?]` and a question to the speaker.

`make check`, `make check-descriptions`, and `make test` pass.
