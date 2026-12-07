# root-cause-fix

A skill that other skills load when they fix defects someone reported and accepted: review findings, bug reports,
failing regression cases. Fixing each report where it was filed adds one special case per report and leaves the cause
in place, so the next review finds the input beside it. This skill fixes each cause once instead:

1. It groups the defects into classes, one class per change that resolves them together, and states the rule each class
   breaks as a sentence about the property, not about the reported line.
2. It searches the other places that compute the same property, and fixes the class at the layer that owns it: a type
   in which the wrong state cannot be built, or one owner every place goes through, before a shared helper.
3. Where a class recurs, it builds a check that finds the whole class (a lint rule, an architecture test, a
   property-based or parity test), runs it on the unfixed code, and keeps it in the build.
4. Where earlier fixes already added cases for the same property, the new fix computes the property and removes those
   cases.
5. It writes a record per class before the code: the rule, the layer, the cousins searched and found, the axes and the
   tests, the boundary the fix must not cross, the check, and the cases it replaces.

It ships no instruction that loads it on its own. `address-review` loads it at its planning step, and `cross-review`
will once it moves onto this skill; load it by name for any other fix of reported defects. The skill that loads it keeps
the decisions about the reports: which are valid, when the user consents to a deferral, where the record lives, and who
reviews the fix. Loaded by name, the agent makes those decisions itself: it asks you before any deferral and tells you
which file holds the record.

## Install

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
