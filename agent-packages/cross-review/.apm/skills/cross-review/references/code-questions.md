# Questions for every change

A top-to-bottom read skips these questions, because no single line raises them. Ask each one explicitly and file a
finding where it applies.

- **Does it solve the stated problem?** When a task statement is given, read it before the diff. A change that solves an
  adjacent problem, or only part of the stated one, is the most expensive defect a review can miss: every other finding
  is about code that should not exist in that form. Without a task statement, skip this question and say so.
- **For a bug fix, is the cause proven and gone?** Ask what in the diff or its tests shows that the cause is removed:
  a test that reproduces the mechanism, not only the symptom. Where nothing does, file a finding that names the symptom
  and the cause left in place. The usual shapes of a fix that only makes the failure rarer are a raised limit or
  timeout, an added retry, a caught and ignored exception, a `sleep` in a test, a disabled or quarantined test, and work
  moved into another process or thread. Such a hunk is not a fix to question where the task asks for the setting
  itself, such as a longer timeout for a slow but correct operation; a task that asks to stop a failure by raising a
  timeout still owes the evidence above. Without a task statement, file the finding and say that it assumes the hunk
  repairs a defect.
- **Is it at the right abstraction layer?** A special case in one caller while the callee's other callers keep the
  defect, a utility that learns about a domain type, a check duplicated next to an existing one. Name the layer that
  owns the invariant, and one other caller that the current placement leaves broken where there is one; a callee with
  a single caller, or a new component with none, has no such caller, and the finding names the owner alone.
- **Does it add surprising behavior?** Something a caller reading the name, the signature, and the documentation would
  not predict: a new default, a silent fallback where an error used to be, a side effect added to a getter, results
  that depend on call order. Name the caller and the call whose outcome changes. A surprise the task asked for is not a
  finding.
- **Does it add quadratic or worse complexity?** A loop over an input-sized collection that calls something linear in
  the same size: `contains` on a list, a re-scan, string concatenation in a loop, a query per element. Name the
  operation and the size that drives it, and say whether that size is bounded; a size capped at a small constant is not
  a finding.
- **Does it break compatibility?** Persisted formats, wire protocols, API shapes, configuration keys, and database
  schemas have readers that outlive a release. Data an older build wrote must stay readable, and an older client must
  stay connectable, unless the task says otherwise.
- **Does it leave a text it did not change false?** Where the change adds an exception to a statement in another file,
  narrows it, or takes precedence over it (a rule of a specification or a decision record, a documented default, a
  contract in a doc comment), read that statement on its own. Where it still states the old behavior, file the finding
  against this change. A follow-up settles it only where that file cannot change in this change, such as an accepted
  decision record or a file in another repository.
- **Is every claim it carries true?** A comment or a doc comment the change adds or leaves above changed code is a claim
  the compiler does not check: one that states something the code does not do is a defect, because the next reader
  believes it. Text the change moves or copies from another file is read as if written now, and a claim about what
  another open pull request or branch does is checked at its current head.
- **Which members of a set does it leave out?** Where the change claims to cover a set, such as the states of a
  protocol, the constants of an enum, or the options of a configuration, take the members from that source rather than
  from the diff, and name each one the code does not handle. A top-to-bottom read misses the case nobody wrote a line
  for.
- **Does each behavior it introduces, changes, or newly relies on have a test?** A behavior of this repository's code
  with no test that would fail without it is a finding. Behavior the change only carries over, as a rename does, owes
  none, and neither does the documented contract of a library it calls.
- **Is it wrong under restart, a race, or partial failure?** A restart between two writes, a second instance racing
  the first, a truncated file, a cancellation halfway through. Ask each one only where the code can meet it: a restart
  where state outlives a call, a race where two callers can run at once, a partial failure where an operation reads or
  writes in more than one step.
