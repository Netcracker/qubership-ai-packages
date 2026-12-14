# Questions for every plan

Ask each question explicitly and file a finding where it applies.

- **Does it solve the stated problem?** When a task statement is given, read it before the document. A plan that solves
  an adjacent problem, or part of the stated one, is the most expensive defect a review can miss. For a bug fix, check
  that the plan names the cause and removes it, rather than making the symptom rarer. Without a task statement, skip
  this question and say so.
- **Is every claim about existing code true?** Open the code for each one: the method exists and has that signature,
  the call returns what the plan says, the callers are the ones the plan lists. A plan built on a misread API is wrong
  in every step that follows it. A claim about what another open pull request or branch does is checked at its current
  head, and a claim the document copied from another file is checked as if written now.
- **Does it contradict a document it leaves unchanged?** A rule that takes precedence over, narrows, or adds an
  exception to a rule of another specification or decision record leaves that rule false until it is amended. Read the
  other rule on its own. Where it still states the old behavior, the document names the amendment, made in the same
  change wherever that file can change in it. A follow-up settles it only where that file cannot change in this change,
  such as an accepted decision record or a file in another repository.
- **Can each step be implemented as written?** A step that does not name the file, the type, or the function it
  changes, or that says "handle X" without saying how, leaves the design to the implementer.
- **Which cases does the plan leave out?** Take the set from something enumerable rather than from memory: the
  constants of an enum, the arms of a `switch`, the options of a configuration, the list in the specification the task
  cites. Walk it and say which member the plan handles and which it never mentions.
- **Is it at the right layer?** Name the component that owns the invariant, and one other caller that a fix in a single
  caller would leave broken where there is one; a component with a single caller, or a new one with none, has no such
  caller, and the finding names the owner alone.
- **Does it break compatibility?** Persisted formats, wire protocols, API shapes, and configuration keys have readers
  that outlive a release. A plan that changes one says how the existing readers are handled.
- **Does each promised behavior get a test, and would the test fail without the change?** A test that passes on the
  old code proves nothing about the new one.
- **Do the steps hold together?** A step that depends on a later one, two steps that contradict each other, and work
  the task does not need are all findings.
