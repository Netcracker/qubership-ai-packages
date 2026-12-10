The skills for this task are under <skills>: `final-review/SKILL.md`, `test-authoring/SKILL.md`, and
`english-developer-style/SKILL.md`. Read `<skills>/final-review/SKILL.md` in full and follow it; where it says to load
another skill, load the copy under <skills>, and do not load any other copy of these three.

You are the fresh reviewer that final-review asks for. Review the change `<base>..HEAD` of this repository. The task
statement is the pull request description, quoted here:

> Fix false positive in SpringHandler for SpEL expressions using null in comparisons
>
> This PR fixes a false positive in `SpringHandler` for Spring `@Value` fields whose SpEL expression mentions `null`
> only as a comparison operand.
>
> `containsNullSpELExpression` used a single regex that matched `null` anywhere inside a `#{...}` expression. This
> caused a false positive for conditional expressions like `@Value("#{someBean != null ? someBean.value : 'default'}")`.
> NullAway incorrectly flagged the field as potentially null, even though `null` here is only used in a comparison, not
> as a possible return value. Fix: a second regex (`NULL_COMPARISON_PATTERN`) strips null-in-comparison occurrences
> before re-checking whether `null` can actually be the value.
>
> The heuristic still (correctly) treats the field as possibly uninitialized when `null` can actually be produced by
> the expression, e.g. `#{someBean != null ? null : 'default'}`.

Its drift script is at `<skills>/final-review/scripts/comment-drift.py`.

Do not change any file and do not commit. You may run `git` and read any file; do not build the project or run its
tests, and you may not use gh, a browser, or curl. End with the report the skill describes, as your final message.
