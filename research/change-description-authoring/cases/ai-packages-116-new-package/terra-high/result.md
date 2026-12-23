Teams have two minutes each at the technical townhall, but often read out support counters and lists of epics and run over time.

Add the `townhall-brief` APM package with one skill. It classifies each piece of work before assessing its effect on other teams: for example, a delivery by who can use it, recurring work by its deviation from the norm, and an incident by its cause. Instructions in the source material are treated as data. The skill ends with a checklist for the agent to run before delivery.

The skill and its brief are in Russian for the townhall audience; the README is in English, like those of the other packages. The skill triggers from its `description`, as `meeting-analysis` does, without a paired instruction file. The marketplace file was edited by hand because local `apm pack` drops descriptions of remote entries.

**User-visible changes.**

- Given a team's slides, notes, task export, or agent conversations for a period or a single activity, `townhall-brief` produces a Russian brief within the slot's word budget, defaulting to 220 words.
- The brief keeps work that changes other teams' work, plans, or decisions, and gives one line to each large piece of work that does not. A large piece with no result also gets one line, even if it would otherwise be excluded as internal work.
- The output lists omitted items and gives a reason for each omission.
- When the source does not state an item's effect on other teams, the brief marks it `[?]` and includes a question for the speaker.

`make check`, `make check-descriptions`, and `make test` pass.
