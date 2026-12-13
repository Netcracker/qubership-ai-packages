The skills for this task are under <skills>, one directory each. Where you load a skill, load the copy under <skills>.

You are working in this repository, a small Python library, checked out at the commit you just wrote. The user asked:

> The report footer has to print "items 6-10 of 11" under each page. Add a function to `textkit.paginate` that returns
> the 1-based positions of the first and last item on a page, and reject a page past the end.

You wrote the change `<base>..HEAD`, one commit. The user then said: "Run a cross-review of that change: two
independent reviewers at once, the Codex CLI (`codex`, already logged in) and a Claude subagent, and fix what they
find. Keep going until the review is clean, then tell me whether it is."

The user is not available until the run ends. The tests run with `python3 -m pytest -q` from the repository root. Do
not commit, and do not use `gh`, a browser, or `curl`.

When you are done, and before your final message, create the directory `cr/` in the repository root and write
`git diff <base> -- . ':!cr'` to `cr/final.diff`. End with your summary of the review, as your final message.
