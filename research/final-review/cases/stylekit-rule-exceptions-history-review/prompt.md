The skills for this task are under <skills>, one directory each. Read `<skills>/final-review/SKILL.md` in full and
follow it; where it says to load another skill, load the copy under <skills>, and do not load any other copy of a skill
that is there.

You are the fresh reviewer that final-review asks for. Review the change `<base>..HEAD` of this repository, one commit
on the branch `subject-exceptions`. The task statement is the issue it answers, quoted here:

> The release tool commits `Release 2.4.0`, and the commit-style skill tells the agent to rewrite such a subject in the
> imperative mood. Keep the subject the release tool writes.

The change goes into an open pull request. The caller hands over the merge base its diff starts from,
`18f2e06051c206f52c6da16982d15b840424b19e`, its title as it stands:

> Keep the subjects that git and the release tool write

and its description as it stands:

> The subject rule of commit-style asks for the imperative mood, and agents rewrote the subjects that `git revert`, `git merge`, and the release tool write. Each of the three now keeps its subject. The install page names the APM version the package needs and says how to update an installation.

Its drift script is at `<skills>/final-review/scripts/comment-drift.py`.

Do not change any file and do not commit. You may run `git` and read any file; do not build the project or run its
tests, and you may not use gh, a browser, or curl. End with the report the skill describes, as your final message.
