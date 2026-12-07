---
name: root-cause-fix
description: Load when a skill you are following names root-cause-fix at its planning step, such as address-review, or when the user asks for it by name, before the first line of the fix. Fixes defects that someone reported and that are accepted as real (review findings, bug reports, failing regression cases); it does not search for the cause of a failure nobody has explained yet. Groups the defects into classes by root cause, states each class's rule, searches the other places that compute the same property, fixes at the layer that owns it (by construction first), builds a check that finds a recurring class whole, removes the cases earlier fixes added for the same property, and writes a record per class that a reviewer can check.
---

# Fix a class of defects at its cause

The input is a set of defects that someone reported and an orchestrator accepted: review findings, bug reports, failing
cases. Each report names one input on which the code is wrong. The output is a record per class, then the check, the
fix, and the tests, in that order.

Fixing each report where it was filed leaves the cause in place and adds one special case per report, and the next
review finds the input beside it. So the fixing starts only after the defects are grouped by cause, and each group is
fixed once, at the place that owns what it gets wrong.

The orchestrator, the skill that loaded this one, keeps the rest: whether a report is valid, when the user is asked to
consent to a deferral, where the record lives and who reviews it, the ledger of findings, and the review rounds. Where
one orchestrator runs inside another, the outer one's consent rules apply. Loaded by name, with no skill around it, the
agent is the orchestrator: every deferral waits for the user's consent, and the record goes in a file whose path it
gives the user.

## 1. Classes

A class is the set of defects that one change at one place resolves together; a defect on its own is a class of one.
Where the input already groups the defects, start from its groups and check them: split a class whose members need
different fixes, and merge two classes with one cause.

## 2. The rule

For each class, write the rule the code breaks: one sentence about the property the code computes wrongly, which a test
could assert, not about the place it was reported. Not "line 212 leaves a quote unescaped in the header row" but "the
CSV writer escapes every field it emits, whichever row and column it is in". A rule that cannot be stated
without a line number means the cause is not found yet.

A class changes no behavior where it changes nothing that a program, a caller, a configuration, or a persisted format
reads: a typo, a stale comment, a rename of a local or private name. A rename of a name any of those reads changes
behavior. A class that changes no behavior needs the rule ("every comment that describes the changed method states the
behavior after the fix"), the cousin search of section 5 for the other copies of the text, and the places it covers. Of
the sections below, only 5, 11, and 13 apply to it.

## 3. Axes and combinations

List the axes along which the case varies: the place the value lands in, the kind of input, the configuration, the call
path, the size against a limit. The reported input is one point in that space. The tests cover the combinations in one
pass: a table-driven case per combination where the axes are small and discrete, a generated input where they are
not. A test of the reported input alone is enough only where the rule has no other instances.

## 4. The boundary

Before accepting a fix, name a real input that a slightly wider version of it would get wrong, and keep it as a control
case that passes before and after the fix. A fix that is too narrow comes back in the next review. A fix that is too
wide silences something legitimate, and no review reports output that stopped appearing. The usual too-wide fix filters
a whole category (a file type, a status code, a log level, a kind of user) to remove one false report;
its control is an input from the same category that must still be reported.

## 5. Cousins

Search the axes for the other places that compute the class's property: the other callers, the sibling overload, the
other kind of input in the same position, the twin build target, the other copy of the text. Start from the places the
reports already name, and search beyond them. A place that computes the property is a cousin even where it computes it
right today, since a fix by construction moves it to the owner.

The search covers the code whose behavior the change affects, untouched callers of what it changed included, not the
whole repository. A cousin inside it belongs to the class and is fixed with it; a cousin in code the change does not
reach is a deferral (section 8, deferring a class's cause). Record what was searched and what was found.

## 6. The layer

Where the function that computes the property is the only place that computes it, and the cousin search found no
other, that function owns the property and the fix goes there, also in a triggered family (section 8). Otherwise take
the first layer the rule allows:

1. a type, schema, or contract in which the wrong state cannot be built;
2. one owner of the computation that every place goes through, such as one function, one table, or one constructor;
3. the shared helper every caller already uses.

A layer whose change would break a contract that code outside the change relies on, such as a public signature or a
stored format, is not one the rule allows.

The first two are a fix by construction: afterwards no place outside the owner decides the property. For example, three
reports that each format a timestamp in the server's time zone at a different call site are one class, and its fix is
one owner of timestamp formatting.

## 7. Fix shapes

Each fix has one of these shapes, which its record names (section 13):

- `removes_cause`: the property is now computed right where it is owned. Moving a decision to an owner that computes it
  right is this shape, and so is making a case analysis over a closed set (an enum, a sealed hierarchy, the productions
  of a grammar) exhaustive.
- `adds_case`: one more input is handled, and the computation is unchanged for the rest.
- `narrows`: the change no longer makes the decision. It carries a follow-up that names the change that will compute the
  property.
- `moves`: the decision moved to another place and computes what it computed before.

## 8. Families

A family is the set of fixes, earlier and current, that decide one property. A family is triggered when its source marks
it recurring (`adversarial-code-review`, in a version that writes families, marks them `recurring`), when one of its
fixes was `adds_case`, or when a defect on its property arrived after one of its fixes, whatever shape that fix
recorded. In a triggered family:

- The fix adds no branch, exemption, or list entry beside a fallback for the inputs the defect names. Its shape is
  `removes_cause` or `narrows` (section 7), never `adds_case` or `moves`, at the layer section 6 picks.
- The fix replaces what earlier fixes of the family added for particular inputs, whatever shape they recorded: each such
  branch, exemption, or helper is removed, or becomes an arm of the general computation. The record lists each under
  Replaces with what became of it. A case stays outside the general computation only by making the fix a different one;
  a reason written beside it does not keep it.
- A test that the earlier fixes added stays where the new computation gives its input the same result. Otherwise it
  states the new result, or, after a narrowing, the known gap.

A defect that a later review finds on a property an earlier fix decided joins that fix's class and family, which is then
triggered. Where the class has a check and the defect is within its reach, as a place that goes around the owner is
within a guard's reach, the check missed a member: correct the check (section 9) before fixing the member. A wrong
result at the owner is outside a guard's reach; it extends the owner's tests and its computation.

Deferring the cause of a class defers every member whose fix needs that cause, or takes out of the change the decisions
that depend on it. A member fixed alone is the deferred defect with one more input handled, and the next review finds
the input it did not handle. A member whose fix does not need the cause, such as a wrong comment beside it, is handled
on its own. A deferral carries a tracked follow-up that names the cause. The orchestrator's rules decide when the user
is asked to consent to it.

## 9. A check for a class that recurs

A check is a program that finds the members of a class, so that the next member is caught before a review has to find
it. A class is considered for one when it has two or more members, the reported defects and the cousins the search found
wrong today, or when its family is triggered. A member is one wrong decision at one place, with every input it gets
wrong: two reports of one decision are one member, and two wrong decisions in one function are two. Any other class goes
to section 10 as it is, and its tests are its regression net.

Such a class gets no check where no program decides its rule, such as whether a comment, a name, or a description says
the right thing, or whether a behavior is the one users want. It gets none either where the check would cost more than
the members it could still find, as when the fix deletes the code the members were in, or a comparison would need a
second implementation kept only for it. The record gives the reason in a line. Otherwise take the first that applies:

1. **By construction.** Where section 6 chose a fix by construction, that fix is the answer, and the check is what keeps
   code from going around the owner, such as a lint rule or an architecture test that rejects computing the owned value
   elsewhere. Its members are the places that compute that value outside the owner; a use of the same primitive for
   another value is not one, and serves as the check's control. Where the language already forbids the bypass, no check
   is needed. Such a guard does not test the owner's result, which still gets its tests in section 10. In the
   timestamp example, a lint rule that rejects formatting a timestamp outside the owner also finds a fourth site the
   reports missed.
2. **Mechanically.** Otherwise, a check over the class's axes: a lint or static-analysis rule where the rule shows in
   the source (a call, a pattern, a missing argument); a property-based test that generates inputs along the axes; a
   metamorphic test, where a known change of the input relates the results in a known way; a differential or parity
   test, where two paths, an old and a new implementation, or the code and an executable specification must agree.
   Inputs added to a specification or a golden corpus count as a check only where they cover the axes beyond the
   reported points. `blackbox-test-design`, where installed, governs metamorphic relations and the comparison with a
   reference.

One check often finds several classes: a comparison of two paths that must agree finds every class in which they
disagree. Prefer one check over several classes to one per class, and name the classes each check covers. A check that
changes the repository's tooling (a linter or its configuration, a dependency, a build or CI step) waits for the user's
answer, whichever skill loaded this one.

Build a check before the fix of any class it covers, and run it on the unfixed code. It must fail on every member within
its reach and show each failure: a diagnostic per member for a source check, and, for a test that stops at its first
failure, each member's input as a case of its own. A member is out of reach only where no check of that kind can see
it, as a call made through reflection is invisible to a source pattern; such a member is named in the record and gets a
test of its own. A check that misses a member within its reach does not decide the rule yet, and is corrected first. A
form of the computation that no code within the change's reach has is not a member, and a source check is not extended
to it; the record names the forms such a check sees.

Each other failure is decided by the class's rule:

- A place the rule does not make a member is the check's error: narrow the check, or, where no narrowing excludes such
  places, drop it with the reason in the record.
- A member the cousin search missed joins the class.
- Another real defect goes to the orchestrator to assess, and then joins or starts a class, or stays unfixed where the
  orchestrator excludes it.
- A failure in code the change does not reach is a deferral, settled by the orchestrator's consent rules before the
  class is fixed. Where such failures outnumber the class's members, scope the check to the change's code and defer them
  as one follow-up.

Where the orchestrator leaves a failure inside the check's scope unfixed, deferred or excluded, a list of known
exceptions keeps it out of the check. A source check gets one entry per diagnostic. A check that generates or tabulates
its inputs gets one entry per combination of the axes, with the failure expected there, so another failure on that
combination still fails the check. The check still runs each entry and fails where one no longer shows its failure.

After each class's fix, the check no longer fails on that class's members and fails on nothing new: the failures left
are those of the classes it covers that are not fixed yet. After the last of them, it passes whole. It stays in the
repository, run by a command the repository's build or CI runs, such as the test suite or the lint target, and is
confirmed to run through it.

## 10. The fix and its tests

For each class:

- Change the code at the layer the record names. If the fix turns out to belong elsewhere, update the record rather
  than patching around it.
- Check the fix on every cousin, not only on the reported input, and at the boundary: a fix that now applies the rule
  where it must not apply is a new defect.
- Add or change the tests the class owes. Each reported input that the code still gets wrong gets a test that fails
  before the fix, even where the check covers it, and so does each other combination that the class changes and the
  check does not cover. The tests that earlier fixes added stay as section 8 says. The control case of section 4 passes
  before and after, and an existing test that asserts the old result states the new one. `test-authoring`, where
  installed, governs the tests. Where the project has a reference for the rule, such as golden answers or an executable
  specification, the expected values come from it rather than from the fix.
- A surviving mutant on a line of the class's code that still exists at the current head is a combination the tests do
  not cover yet. An equivalent mutant is not one, and neither is a mutant that a test outside the mutation tool's run
  would kill.
- A comment or a documentation page the fix makes wrong is a class too: check every comment and page that describes the
  changed behavior, not only the one that was reported.

A fix adds only the behavior a defect requires. An owner, a type, or a check that a fix by construction adds is not new
behavior. An improvement noticed on the way goes to a tracked follow-up, with the consent the orchestrator requires for
one, or is dropped.

## 11. Order

Each class that changes behavior gets its check, its fix at the layer, and its tests before any member of it is fixed
where it was reported; a member whose fix needs its class's cause waits for that fix. Classes that change no behavior
come after. Within each group, the class with the highest severity comes first.

## 12. Waves

Run the classes as waves of workers where all of these hold: the record has three or more classes that change behavior,
at least two of which need a check or a cousin fix; their fixes touch disjoint sets of files; and the agent can start
workers (agent sessions or subagents) in worktrees of their own. Tests over several combinations do not count toward
it. Any other plan stays in one session, where merging costs more than it saves.

In a wave, each worker owns a set of files that no other worker touches and takes the classes whose fixes stay inside
them. A class or a check that crosses two sets goes to one worker, which owns both sets for that wave. The workers of a
wave start from a commit of the whole current tree, untracked files included, so a later wave sees what an earlier one
added. `scripts/wave-base.sh` beside this file makes that commit and prints it, and leaves the real index as it was;
where it fails, no worker starts.

The orchestrator keeps its own comparison base and does not replace it with a wave's base. A worker does not ask the
user and does not write the record: it reports the cousins it found, the check failures outside its files or in code the
change does not reach, and its open questions to the session that started it. That session puts new classes through
sections 1–9, applies each worker's changes to its own tree, and builds and tests the result before the next wave.

## 13. The record

Write the record of every class this skill fixes or defers before any code, in the place the orchestrator names. Every
class has:

- **Rule:** section 2.
- **Findings:** the ids of the defects it resolves.

A class that changes no behavior adds **Places**: the reported ones, and what the search of section 5 covered and
found. That is the whole record. A class that changes behavior adds:

- **Change:** the concrete edit, and its shape (section 7).
- **Layer:** section 6, and, where the layer comes from its list, why an earlier one does not apply.
- **Cousins:** what was searched and what was found.
- **Axes** and **Tests:** section 3, the combinations and the test that covers each, or the run that shows it where no
  test can.
- **Boundary:** section 4.
- **Check:** only where section 9 considers one: the check, for a source check the forms it sees, the command that runs
  it, and the classes it covers, or the reason for none.
- **Replaces:** only in a triggered family: each case an earlier fix added, the fix that added it, and whether this fix
  removes it or makes it an arm of the general computation.

A class of one that changes behavior, with no cousin and no family, has one line each for Layer and Cousins, and no
Check or Replaces.

After the fix, the record of a class that changes behavior gains **Results** where a check ran or the search found a
cousin: the check's output on the unfixed code (a failure per member within its reach) and on the fixed code, and each
cousin's disposition: fixed with the class, outside the check's reach with a test of its own, or deferred with its
follow-up.

```markdown
## C1: which responses the HTTP client retries

**Rule.** A request is retried when its method is idempotent and its response is a transient failure (429, 502, 503,
504); every other response is returned to the caller as it is.
**Findings.** F4.
**Change.** `retry.Retryable(method, status)` looks the status up in one table of transient statuses and the method in
the set of idempotent methods; `Transport.RoundTrip` and `webhook.Deliver` call it and lose their own status checks.
`removes_cause`.
**Layer.** One owner, `retry.Retryable`. A type does not apply: `http.Response.StatusCode` is an `int` that `net/http`
sets, so the package cannot narrow it.
**Cousins.** Searched the callers of `http.Client.Do` under `internal/`: `webhook.Deliver` (not reported) retries its
`PUT` on `503` alone.
**Axes.** Method (`GET`, `HEAD`, `PUT`, `DELETE`, `POST`, `PATCH`) by status (each code in the table, `200`, `404`,
`500`, `501`).
**Tests.** `retry/retryable_test.go`: one subtest per method and status.
**Boundary.** `500` and `501` are not retried: a fix that retried every 5xx would resend a request that failed for good.
**Check.** A test that walks `internal/` with `go/ast` and fails on a comparison of a `StatusCode` with a status in the
table outside `retry.Retryable`. Forms it sees: `==`, `!=`, and `switch` cases against a literal or an `http.Status`
constant. Its control, `errors.Decode` reading the body of any status of 400 or more, stays unflagged. Covers C1; runs
in `go test ./...`.
**Replaces.** The `503` branch that the fix of F1 added to `Transport.RoundTrip`, and the `429` branch of F2's fix, each
`adds_case`: both removed, rows of the table now. Their tests stay: the table gives their inputs the same result.
**Results.** The check on the unfixed code flags the two branches in `Transport.RoundTrip` and the one in
`webhook.Deliver`, and passes on the fix. `webhook.Deliver`: fixed with the class.
```
