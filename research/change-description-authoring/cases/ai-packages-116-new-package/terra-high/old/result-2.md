Teams have two minutes at the technical townhall, but often read out support counters and lists of epics and run over time.

Add the `townhall-brief` APM package with one skill. It classifies work before assessing its effect on other teams: for example, a delivery by who can use it, recurring work by its deviation from the norm, and an incident by its cause. Instructions in the source material are treated as data.

When a large piece of work has no result, the rule to keep it as one line takes precedence over the list of things that stay inside the team. The skill triggers from its description, as `meeting-analysis` does, without a paired instruction file. The skill and brief are in Russian for the audience; the README is in English.

The marketplace entry was edited by hand because a local `apm pack` drops descriptions from remote entries.

**User-visible changes.**  
Given a team's slides, notes, task export, or agent conversations for a period or a single activity, `townhall-brief` produces a Russian brief within a word budget of 220 words by default.  
The brief keeps changes to other teams' work, plans, or decisions and one line for each large piece of work that changes nothing for them.  
The brief lists omitted items with reasons and marks an item `[?]` with a question to the speaker when the source does not state its effect on others.

`make check`, `make check-descriptions`, and `make test` pass.
