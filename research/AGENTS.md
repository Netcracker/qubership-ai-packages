# Research artefacts

Everything under `research/` is a research tool: a skill's cases, their fixtures, probes, and checks, the grades and
analyses of its runs, and the scripts that compute them. A maintainer runs them now and then, on their own machine,
against inputs committed to this repository and reviewed in a pull request. Treat those inputs as trusted. A probe that
imports the patch a model wrote runs it on the maintainer's machine, as the case README says; that is the design, not a
defect.

A run of the cases costs model sessions, so rank a defect in these files by what it does to a conclusion drawn from
them:

1. Major: a check, a probe, or a grade gives the wrong verdict on a committed result, or a README or analysis
   misstates what the runs measured: a count, a cost, the skill revision a result stands for.
2. Minor: a check would give the wrong verdict, either way, on an output that no committed run produced but the skill's
   text asks for.
3. Outside scope: a new case, check, or control for an output that no committed run produced and the skill does not
   ask for, an unusual Git or file system setup, and sandboxing of the maintainer's own runs. Raise one when a run
   shows the gap.

A gap in a skill that a case exposes, outside the change under review, goes to the issue tracker with the run that
shows it, not to a new rule in the case.

The files a model wrote (each case's `results/` and the grades and analyses under `analysis/`) are kept as written: do
not reformat or correct them, and `.github/super-linter.env` keeps them out of the Markdown lint. Fix a wrong statement
in the hand-written README that cites them instead. A case's `prompt.md` is a hand-written input: a change to it re-runs
the case.
