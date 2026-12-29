from pathlib import Path
import difflib
def patch(n,s,a,b):
    s=['test-authoring','final-review','adversarial-code-review'][s]
    p=f'agent-packages/{s}/.apm/skills/{s}/SKILL.md'
    t=Path('results/input',p).read_text()
    assert t.count(a)==1,a
    Path(f'patches/H{n}.diff').write_text(''.join(difflib.unified_diff(t.splitlines(True),t.replace(a,b).splitlines(True),'a/'+p,'b/'+p)))
patch(1,0,'''The partition set against the specification is a judgment no tool checks. Make it from the specification and the
existing tests, and stop when every partition of the changed input has one case, every boundary of it has a case, every
partition of a varied argument that the changed behavior distinguishes has one, and every feasible column and transition
the change reached has one, counting the tests that already exist, and a run the change records where the repository's
existing test harness cannot express the case.''','''Cover the partitions, boundaries, decision columns, and transitions above with as few inputs as distinguish them.
Count existing tests and recorded runs for cases the harness cannot express. Before keeping a new input, name a
wrong result that would pass all the other checks without it. Drop the input if there is none. A mutant only that
input kills is one such fault. Even a clean mutation run leaves gaps where a required behavior has no code to mutate.''')
patch(2,1,'### Item 3: boundaries, partitions, and the negative control','''Where the change edits existing tests, list each expectation it changes or removes and the stated behavior change
that accounts for it (test-authoring §3). Include a check weakened by a change in its inputs or expected data.
If no stated change accounts for a loss of protection, ask to restore the check. If only setup changed, say
`expectations unchanged`.

### Item 3: boundaries, partitions, and the negative control''')
patch(3,2,'''Check that tests have descriptive names, cover behavior and regression paths, and would catch an incorrect
implementation.''','''Check test names and regression coverage. Where the change connects two components, trace the value between them
in the test. If the test supplies the value the changed connection must carry, name a wrong value the change
could pass undetected and ask for a check through the connection. Skip the request where another test checks it.''')
patch(4,0,'''A
  mock of an in-process collaborator tests a fiction.''','''Classify a
  replacement by the work it skips. Injecting canned answers in place of a local component still stubs that
  component. If its decisions affect the result, run it and replace only the dependency that meets a reason above.''')
patch(5,0,'''Compare a whole value only where the whole value is the behavior, such as
  a pure function's result, and keep at most one whole-equality test per common case. Whole-object equality on an
  entity fails the day an unrelated field is added.''','''Apply this rule inside collections too. Check order and counts where promised, and
  compare each element on the fields the contract fixes. Use whole equality only for a complete specified value,
  at most once per common case.''')
patch(6,0,'''the same file writes inline: that test then calls the helper in place of its copy, with its expectations unchanged,
  and the part of the setup its expectation depends on stays in its body.''','''the same file writes inline. Leave setup that §7 allows to repeat in place. Otherwise replace only that setup
  with the call and check that each old case still runs with the same inputs and expectations.''')
patch(7,0,'''One case per feasible column, so the
  happy column is not the only one tested.''','''Merge columns that differ only in a
  condition the specification makes irrelevant for that outcome. Keep each distinct reason for the outcome.''')
patch(8,1,'''Is there a test at the smallest level that can observe the changed behavior through the unit's interface?''','''For each changed result, identify the smallest test that observes it through the unit's interface.
Where a larger test repeats it, ask which failure only the larger test catches. Ask to drop a new duplicate
only if the smaller test covers the same failure and the larger test checks nothing else.''')
patch(9,2,'''Distinguish evidence supplied by CI, builds, manual checks, screenshots, benchmarks, and before/after comparisons from
verification actually performed during this review.''','''Separate supplied evidence from checks you ran. Where the change cites a mutation score, match the promised
outcomes to assertions. Flag a missing outcome even if every mutant died. Leave an equivalent survivor alone
where the change shows why callers cannot tell the difference.''')
patch(10,0,'''The other cases may pass on the base commit; each still names the production change that would fail it (§1).''','''The other cases may pass on the base commit. Where the repository sets a retention policy, apply it after
demonstrating the fix. Record the input and both results for a case the policy leaves out of the suite.''')
