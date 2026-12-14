# Research artefacts

Everything under `research/` is a research tool: a skill's cases, their fixtures, probes, and checks, the grades and
analyses of its runs, and the scripts that compute them. A maintainer runs them on their own machine, against inputs
committed to this repository and reviewed in a pull request, or pinned by it, such as a tag of another repository that
a case checks out with its own instructions. Treat those inputs as trusted; an input fetched at run time and not pinned,
such as a branch tip or a latest release, is not covered. A check that builds or runs the code a model wrote runs it on
the maintainer's machine; that is the design, not a defect.

A run of the cases costs model sessions, so a committed result outweighs a hypothetical one. Rank a defect in these
files by what it does to a conclusion drawn from them:

1. Major: a script loses the output of a session it started, a check, a probe, or a grade gives the wrong verdict on a
   committed result, or a README or analysis misstates what the runs measured: a count, a cost, the skill revision a
   result stands for.
2. Minor: a check would give the wrong verdict, either way, on an output that no committed run produced but the skill's
   text asks for.
3. Outside scope: a new case, check, or control for an output that no committed run produced and the skill does not
   ask for, an unusual Git or file system setup, and sandboxing of the maintainer's own runs.

A gap in a skill that a case exposes, outside the change under review, goes to the issue tracker with the run that shows
it, not to a skill edit or a new check in the same pull request.

The files a model wrote (a case's results, under `<model>/` or `results/`, and the grades and analyses under
`analysis/`) are kept as written: a new run replaces them whole, and nothing else edits them. `.github/super-linter.env`
keeps them out of the Markdown lint. Fix a wrong statement in the hand-written README that cites them instead. A case's
`prompt.md` is a hand-written input; when a change to it re-runs the case, see `agent-packages/AGENTS.md`, section
"Testing a skill against its cases".
