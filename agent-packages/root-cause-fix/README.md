# root-cause-fix

A skill that other skills load when they fix defects someone reported and accepted: review findings, bug reports,
failing regression cases. Fixing each report where it was filed adds one special case per report and leaves the cause
in place, so the next review finds the input beside it. This skill fixes each cause once instead:

1. It groups the defects into classes, one class per change that resolves them together, and states the rule each class
   breaks as a sentence about the property, not about the reported line.
2. It searches the other places that compute the same property, and fixes the class at the layer that owns it: a type
   in which the wrong state cannot be built, or one owner every place goes through, before a shared helper.
3. Where a class has several members or was fixed before, it builds a check that finds the members of the class (a lint
   rule, an architecture test, a property-based or parity test), runs it on the code before the fix, and keeps it in
   the build. It builds none where no program can decide the rule or the check would cost more than it could find.
4. Where an earlier fix handled its input and left the faulty decision, which the skill learns from the caller's records
   or from the history of the lines, the new fix computes the property and removes the earlier cases.
5. It shows each fix where the difference can be observed: a test that fails before the fix where the repository's tests
   can express the defect, otherwise a run, a render, or a measurement. The cases cover the axes of the class's rule as
   `test-authoring` counts them for a bug fix; the package installs `test-authoring` with it.
6. It writes a record for each class it fixes or defers before the code: the rule, the layer, the cousins searched and
   found, the axes and the tests, the boundary the fix must not cross, the check, and the cases it replaces.

It ships no instruction that loads it on its own. `address-review` loads it at its planning step; load it by name for
any other fix of reported defects. The skill never asks the user: the skill that loads it decides which reports are
valid, which code a fix may change, where the record lives, and who reviews the fix. It also decides four things the
skill hands it: a defect outside that code or outside the classes, a fix that needs tooling the repository does not
have, a fix by construction that edits places that are right today, and the deferral of a class's cause. Loaded by
name, the agent makes those decisions itself: it asks you about each of the four and tells you which file holds the
record.

## Install

The package depends on `test-authoring` through a relative path, which APM resolves from 0.20.0 on; an older APM
does not install it.

```sh
apm install Netcracker/qubership-ai-packages/agent-packages/root-cause-fix
```

Or add it to your `apm.yml` by hand:

```yaml
dependencies:
  apm:
    - Netcracker/qubership-ai-packages/agent-packages/root-cause-fix#<ref>
```

Replace `<ref>` with the release tag, branch, or commit SHA you want to pin.

Then run `apm install` and `apm compile`.
