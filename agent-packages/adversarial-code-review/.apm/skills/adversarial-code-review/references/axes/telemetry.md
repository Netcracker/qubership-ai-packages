# Axis: telemetry

Can someone who holds only what the change emits, a log record, a metric, a span, or the text of an error, tell what
happened and what to do, and can the host afford what the change emits? Load `telemetry-authoring` and the reference
file it names for the repository's ecosystem. Wording, tense, sentence length, and dialect of a message belong to the
developer-style skill of the language the message is written in (`english-developer-style` for English); load it too.

## Check

Run the skill's *Review checklist* over the diff, and record every item in the coverage file, by the coverage format in
`references/sharding.md`. Beyond the calls the diff touches, the check reaches these:

- Every branch the change adds that ends in a failure, a retry, a fallback, a clamped value, or a state a reader may
  wait on: name the signal it owes and does not emit. A branch that emits nothing is a finding only where the skill says
  the fact owes a signal.
- The text of every exception, error response, or failed build, CLI, or CI check that the change adds or rewords and
  that is output text, read in its rendered samples as well as in the code (*Output text* in
  `references/finding-rules.md`): whether a reader who holds only that text can tell what failed and what to do. Where
  the axis runs sharded, the shard that holds the code building a message reads its samples wherever they are, and the
  shard listed first in `<work>/shards/PLAN.md` reads a changed message that no shard's code builds, such as one in a
  message catalog. Where a decision record in the change prescribes such text, *Decision records* in
  `references/finding-rules.md` decides what the record owes; the text the code emits is still checked here.
- Every thread, task, or goroutine the change starts, and every outbound call that takes a context: whether the
  caller's context crosses it.
- Every wait, worker, or scheduler the change adds or replaces: whether a stuck run stays diagnosable with the tools
  the project's users already have. Where a thread dump stops listing the worker threads, or the stack trace of a
  query that moved onto an event loop ends in the loop instead of the caller, name the tool and what it no longer
  shows, and ask how a user finds the stuck work now.
- A published signal the change removes or renames, in a service a metric or a record the default configuration emits:
  ask where a dashboard, an alert, or a parser reads it.

## Severity

A failure that the change makes silent, where an operator acted on the signal before, is `major`, and so is a metric
attribute with unbounded values on a path that runs per request. A log call beside a throw or return of the same error,
an error text that names neither the input nor the remedy, and a log level that disagrees with its neighbors where an
alert filters on it are `minor`. A log level that no alert reads and that keeps a per-unit record out of the default
output, where the neighbors use another, is a `nit`.
