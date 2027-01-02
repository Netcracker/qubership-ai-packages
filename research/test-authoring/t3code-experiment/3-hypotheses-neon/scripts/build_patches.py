#!/usr/bin/env python3
"""Generate clean unified diffs (patches/H01.diff .. H10.diff) against origin/main (86ee2b90)
and run check-skill.sh on every test-authoring and final-review patch."""
import subprocess
from pathlib import Path

BASE = Path("/home/t3/research/2026-12-29-skill-hypotheses-neon")
REPO = BASE / "repo-skills"
PATCHES = BASE / "patches"
PATCHES.mkdir(parents=True, exist_ok=True)

TA_SKILL = "agent-packages/test-authoring/.apm/skills/test-authoring/SKILL.md"
TA_VITEST = "agent-packages/test-authoring/.apm/skills/test-authoring/references/javascript/vitest.md"
FR_SKILL = "agent-packages/final-review/.apm/skills/final-review/SKILL.md"
ACR_SKILL = "agent-packages/adversarial-code-review/.apm/skills/adversarial-code-review/SKILL.md"


def reset_repo():
    subprocess.run(["git", "-C", str(REPO), "checkout", "--", "."], check=True)
    subprocess.run(["git", "-C", str(REPO), "clean", "-fd"], check=True)


def apply_replacements(edits):
    for rel, old, new in edits:
        p = REPO / rel
        txt = p.read_text(encoding="utf-8")
        assert old in txt, f"Target not found in {rel}:\n{old[:160]}"
        assert txt.count(old) == 1, f"Target occurs {txt.count(old)} times in {rel}"
        p.write_text(txt.replace(old, new, 1), encoding="utf-8")


def save_patch(hid, check_pkg=None):
    diff = subprocess.run(["git", "-C", str(REPO), "diff"], capture_output=True, text=True, check=True).stdout
    assert diff.strip(), f"Empty diff for {hid}"
    out = PATCHES / f"{hid}.diff"
    out.write_text(diff, encoding="utf-8")
    check_res = "n/a"
    if check_pkg:
        r = subprocess.run(
            ["bash", str(REPO / "agent-packages/test-authoring/scripts/check-skill.sh"), str(REPO / check_pkg)],
            capture_output=True, text=True,
        )
        check_res = "PASS" if r.returncode == 0 else f"FAIL:\n{r.stdout}{r.stderr}"
    # Also check max line length <= 120 on added prose lines (outside tables)
    long_lines = []
    for ln in diff.splitlines():
        if ln.startswith("+") and not ln.startswith("+++"):
            body = ln[1:]
            if not body.startswith("|") and len(body) > 120:
                long_lines.append((len(body), body[:80]))
    print(f"{hid}: saved ({len(diff.splitlines())} diff lines), check-skill={check_res}, long_lines(>120)={len(long_lines)}")
    if long_lines:
        for l, s in long_lines:
            print(f"   LONG ({l}): {s}")
    reset_repo()


HYPOTHESES = [
    ("H01", "agent-packages/test-authoring", [
        (
            TA_SKILL,
            """- **Each boundary and its neighbors.** For an ordered input, test the minimum, the maximum, and the value just outside
  each (two-value analysis); add the value just inside where a wrong operator is plausible, since `x <= 10` written as
  `x == 10` passes 10 and 11 and fails only on 9.""",
            """- **Each boundary and its neighbor.** For an ordered input, test the minimum, the maximum, and the value just outside
  each (two-value analysis). Add the value just inside only where the change modifies the boundary comparison itself and
  a wrong operator is plausible (`x <= 10` written as `x == 10`).""",
        ),
        (
            TA_SKILL,
            """The partition set against the specification is a judgment no tool checks. Make it from the specification and the
existing tests, and stop when every partition of the changed input has one case, every boundary of it has a case, every
partition of a varied argument that the changed behavior distinguishes has one, and every feasible column and transition
the change reached has one, counting the tests that already exist, and a run the change records where the repository's
existing test harness cannot express the case. For a bug fix, each axis of the rule the bug broke counts as a changed
input, except where the bug-fix paragraph of this section lets the explicit case alone be the test or names a case as an
open defect. Name a partition in the commit message, the pull request description, or the ledger or fix record a review
of the change is handed, only where the change leaves it untested, with the reason, or where the specification leaves
its expected behavior open; ask about the second where the session has a user to ask.""",
            """The partition set against the specification is a judgment no tool checks. Make it from the specification and the
existing tests, and stop when every partition of the changed input has one case, every boundary of it has a case, every
partition of a varied argument that the changed behavior distinguishes has one, and every feasible column and transition
the change reached has one, counting the tests that already exist, and a run the change records where the repository's
existing test harness cannot express the case. Each case you add has to fail on a plausible fault that no other test in
the suite already catches; do not multiply combinations of inputs that exercise the same rule or failure mode. Where a
mutation tool runs on the diff, a new test that kills no additional mutant and exercises no unhandled case from the
specification adds maintenance cost without protection and stays out. For a bug fix, each axis of the rule the bug
broke counts as a changed input, except where the bug-fix paragraph of this section lets the explicit case alone be the
test or names a case as an open defect. Name a partition in the commit message, the pull request description, or the
ledger or fix record a review of the change is handed, only where the change leaves it untested, with the reason, or
where the specification leaves its expected behavior open; ask about the second where the session has a user to ask.""",
        ),
    ]),
    ("H02", "agent-packages/test-authoring", [
        (
            TA_SKILL,
            """- **Prefer the real dependency; then a fake; then a stub; and interaction verification only where the interaction
  is the contract**: an outbound command to an unmanaged out-of-process dependency, or a call the behavior
  promises to avoid. Leave the real thing only where it is slow, non-deterministic, or cannot be constructed
  in the test. A fake is a working implementation with a shortcut (an in-memory store); a stub returns canned values. A
  mock of an in-process collaborator tests a fiction. `Unavoidable` is a claim: the reviewer asks which of the three
  reasons applies, and which side effects the double drops.""",
            """- **Prefer the real dependency; then a fake; then a stub; and interaction verification only where the interaction
  is the contract**: an outbound command to an unmanaged out-of-process dependency, or a call the behavior
  promises to avoid. Leave the real thing only where it is slow, non-deterministic, or cannot be constructed
  in the test. A fake is a working implementation with a shortcut (an in-memory store); a stub returns canned values. A
  mock of an in-process collaborator tests a fiction, and a partial stub or empty override of an internal service
  injected through a dependency container, service locator, or module mock is such a mock, not a fake: it breaks as
  soon as the unit calls another method on that collaborator. Construct the real in-process collaborator, or the
  module's standard test assembly, and reserve fakes for process or I/O boundaries. `Unavoidable` is a claim: the
  reviewer asks which of the three reasons applies, and which side effects the double drops.""",
        ),
        (
            TA_VITEST,
            """`sequence.shuffle` in the config (or `--sequence.shuffle`) randomizes the order and prints the seed;
`--sequence.seed=<num>` replays it. `vi.mock` of a module the repository does not own is the shape §6 rejects; wrap
the module and fake the wrapper.""",
            """`sequence.shuffle` in the config (or `--sequence.shuffle`) randomizes the order and prints the seed;
`--sequence.seed=<num>` replays it. `vi.mock` of a module the repository does not own is the shape §6 rejects; wrap
the module and fake the wrapper. A `vi.mock` of the repository's own internal module, or a partial `Layer.mock` or
`Layer.succeed` stub of an in-process service, is a mock of an in-process collaborator (§6), not a boundary fake; wire
the real collaborator or the package's standard test layer and fake only the process or I/O boundary.""",
        ),
    ]),
    ("H03", "agent-packages/test-authoring", [
        (
            TA_SKILL,
            """- **A surviving mutant on a changed line.** Where the repository runs a mutation tool, read its verdict as the tool
  defines it: *no coverage* is a missing test where the tool matched the coverage to the source; a mutant that does not
  compile is no information; *survived* on a line the change touched is a candidate gap, and the writer settles it. A
  survivor that changes behavior the specification defines is a missing or weak test, and the test is strengthened or
  added; a survivor that changes no observable behavior is equivalent, and is explained in the pull request, since no
  test is owed to tell two equivalent implementations apart; a survivor the writer cannot place is reported as
  unresolved, not as covered. Scope the run to the diff.

**A coverage figure is evidence of neither.** A line can be executed by a test that asserts nothing about it, so
`coverage is 92%` in a pull request answers no question about whether a test can fail. Do not offer it, and do not
demand it as the gate; ask for the red run or the mutation verdict.""",
            """- **A surviving mutant on a changed line.** Where the repository runs a mutation tool, read its verdict as the tool
  defines it: *no coverage* is a missing test where the tool matched the coverage to the source; a mutant that does not
  compile is no information; *survived* on a line the change touched is a candidate gap, and the writer settles it. A
  survivor has four outcomes. One that changes behavior the specification defines is a missing or weak test, and the
  test is strengthened or added. One that changes no observable behavior and produces simpler code is a signal to
  simplify the code the same way, unless the original exists for speed or as a deliberate guard. One that changes no
  observable behavior and stays for that reason is equivalent, and is explained in the pull request, since no test is
  owed to tell two equivalent implementations apart. One the writer cannot place is reported as unresolved, not as
  covered. Scope the run to the diff. A clean mutation run still does not show that the change is complete: the tool
  mutates code that exists, so a case the code never handles yields no mutant, and a test bound to mocks (§6) can kill
  mutants without testing the real behavior. Compare the cases with the specification (§4), and drop any extra test
  that kills no additional mutant and exercises no unhandled case from the specification.

**A coverage figure alone is evidence of neither.** Diff coverage shows which changed lines no test executes, which is
necessary before mutation testing, not proof that an assertion pins their behavior. A line can be executed by a test
that asserts nothing about it, so `coverage is 92%` in a pull request answers no question about whether a test can
fail. Do not offer coverage alone as the gate; pair it with the red run or the mutation verdict.""",
        ),
        (
            TA_SKILL,
            """| **A tool's verdict** | The mutation verdict, read as the tool defines it; coverage as the non-signal it is | The tool's own report, scoped to the diff |
| **A judgment** | The partition set against the specification; the rule a bug broke and the axes it depends on, or why §4 lets the explicit case alone be the test; the transformation and the mapping of a relation against the specification, and the step where a defect would break it (§4); the three reasons to leave the real dependency; whether a flaky fix belongs in the code; whether a surviving mutant is equivalent; the level choice of §3; whether the cases that share an act belong to one rule, and whether one act evaluates each of its inputs on its own (§7) | Made from the specification, the code, and the repository's conventions, and stated in the pull request in a sentence each only where a reviewer reading the diff would decide otherwise. A question only where an unresolved ambiguity would change the expected behavior, the scope, or the test strategy. A surviving mutant is a candidate gap the writer settles: a missing or weak test where it changes behavior the specification defines, an equivalent mutant explained in the pull request where it does not, and an unresolved one reported as such |""",
            """| **A tool's verdict** | The mutation verdict, read as the tool defines it; diff coverage as a prerequisite that finds unexecuted changed lines, never a standalone gate | The tool's own report, scoped to the diff |
| **A judgment** | The partition set against the specification; the rule a bug broke and the axes it depends on, or why §4 lets the explicit case alone be the test; the transformation and the mapping of a relation against the specification, and the step where a defect would break it (§4); the three reasons to leave the real dependency; whether a flaky fix belongs in the code; whether a surviving mutant is equivalent or simplifies the code; the level choice of §3; whether the cases that share an act belong to one rule, and whether one act evaluates each of its inputs on its own (§7) | Made from the specification, the code, and the repository's conventions, and stated in the pull request in a sentence each only where a reviewer reading the diff would decide otherwise. A question only where an unresolved ambiguity would change the expected behavior, the scope, or the test strategy. A surviving mutant is a candidate gap the writer settles: a missing or weak test where it changes behavior the specification defines, code simplified where the mutant is unobservable and simpler (outside speed or deliberate guards), an equivalent mutant explained in the pull request where it stays, and an unresolved one reported as such |""",
        ),
    ]),
    ("H04", "agent-packages/test-authoring", [
        (
            TA_SKILL,
            """**A change owes no test when it cannot change behavior.** A rename, a move, a formatting pass, a comment, and a
regenerated file whose output is unchanged owe nothing. A dependency bump, a regeneration whose output moved, and a
build or configuration change are the other case: they can change behavior, and an unchanged green suite is evidence
only over the surface that suite already covers. Name that surface, or test the behavior the bump was made for. A test
written for a change that cannot alter behavior asserts the decision rather than the behavior, which is §5's change
detector.""",
            """**A change owes no test when it cannot change behavior.** A rename, a move, a formatting pass, a comment, and a
regenerated file whose output is unchanged owe nothing. A dependency bump, a regeneration whose output moved, and a
build or configuration change are the other case: they can change behavior, and an unchanged green suite is evidence
only over the surface that suite already covers. Name that surface, or test the behavior the bump was made for. A test
written for a change that cannot alter behavior asserts the decision rather than the behavior, which is §5's change
detector.

**Where the repository defines a retention bar, prove the fix and commit only the tests that clear the bar.** Some
repositories set a policy in their instructions that separates proving a fix from keeping a permanent test, based on
the cost of a regression. Under such a policy, still observe the bug red on the base commit and green after the fix
(§1), commit permanent tests for every case that clears the bar (always keeping high-consequence areas such as
security, data integrity, persistence, and protocol invariants), and during review recommend dropping an existing test
that falls below the bar or duplicates another test's fault coverage without adding protection. Without such a policy
in the repository's instructions, keep every case §4 owes.""",
        ),
        (
            TA_SKILL,
            """- Does the change owe a test, and is the evidence for a dependency bump, a regeneration, or a build or configuration
  change enough (§3)?""",
            """- Does the change owe a permanent test under §3 (including any retention bar the repository defines), and is the
  evidence for a dependency bump, a regeneration, or a build or configuration change enough (§3)?""",
        ),
    ]),
    ("H05", "agent-packages/test-authoring", [
        (
            TA_SKILL,
            """- **Several assertions on one behavior report together.** `assertAll`, `expect.soft`, `t.Error`, and `EXPECT_*` show
  every failed assertion in one run; a hard abort (`t.Fatal`, `require`, `ASSERT_*`) is for the point after which
  continuing is meaningless, such as a nil result the next line dereferences.""",
            """- **Group independent assertions when stopping early hides useful diagnosis.** Use `assertAll`, `expect.soft`,
  `t.Error`, or `EXPECT_*` when a test checks several independent fields and seeing all mismatches together saves a
  second run; one structured comparison on the defined fields (§6) or sequential assertions where later checks depend
  on earlier ones need no soft wrapper. Reserve hard aborts (`t.Fatal`, `require`, `ASSERT_*`) for prerequisites after
  which continuing is meaningless.""",
        ),
        (
            TA_VITEST,
            """`expect.soft(actual).toBe(expected)` records the failure and continues, and the test reports every soft failure as
its own block; a chain of bare `expect` calls stops at the first. Use `expect.soft` for several assertions on the
fields of one result.""",
            """`expect.soft(actual).toBe(expected)` records the failure and continues, and the test reports every soft failure as
its own block; a chain of bare `expect` calls stops at the first. Use `expect.soft` when checking several independent
properties where stopping on the first hides useful diagnosis; prefer a single assertion on the defined fields when
that already prints the full diff.""",
        ),
        (
            TA_SKILL,
            """Two helpers that build the same thing with a few lines different are the copied setup of §7 one level
  up, however many lines differ: the reader compares the bodies to learn which one a test needs. This holds for a helper
  the change itself added beside an existing one, and for one the new test extracts from setup that an existing test in
  the same file writes inline: that test then calls the helper in place of its copy, with its expectations unchanged,
  and the part of the setup its expectation depends on stays in its body.""",
            """Two helpers that build the same thing with a few lines different are the copied setup of §7 one level
  up, however many lines differ: the reader compares the bodies to learn which one a test needs. Extract a helper from
  setup an existing test writes inline, and switch that test to call it with its expectations unchanged, only where the
  shared setup is longer than §7 principle 2 allows repeating; for a shorter setup, repeat it in the new test and leave
  the existing test untouched.""",
        ),
    ]),
    ("H06", "agent-packages/final-review", [
        (
            FR_SKILL,
            """Then read the claims the other way. A hunk that changes behavior, a version, or a dependency beyond what the claimed
change needs is a finding, however small, where no sentence of the commit message, or of the pull request text that *The
pull request* reads, claims it: a version bump carried over from another branch, a dependency moved in a file the change
otherwise does not touch. The tests of a claimed change, and the generated or lock output it produces, are claimed with
it. The request is a sentence that claims the hunk, with the run that checks it, or the hunk moved to a change of its
own. A hunk outside that scope, such as a typo fixed in a comment or a page, needs no claim, and the report does not
mention it.""",
            """Then read the claims the other way. A hunk that changes behavior, a version, or a dependency beyond what the claimed
change needs is a finding, however small, where no sentence of the commit message, or of the pull request text that *The
pull request* reads, claims it: a version bump carried over from another branch, a dependency moved in a file the change
otherwise does not touch. The tests of a claimed change, and the generated or lock output it produces, are claimed with
it. The request is a sentence that claims the hunk, with the run that checks it, or the hunk moved to a change of its
own. A hunk outside that scope, such as a typo fixed in a comment or a page, needs no claim, and the report does not
mention it.

**Edited or removed expectations in existing tests.** Where the diff edits or deletes existing test files, list each
existing expectation that was changed, weakened, or removed (including an existing test deleted during refactoring)
beside the stated behavior change that explains it (`test-authoring` §3, *A deliberate behavior change updates the
tests that encode the old behavior*). Edits that leave expectations unchanged, such as updated imports, helper
signatures, or mock wiring, are not listed. An edited, weakened, or removed expectation that no stated behavior change
explains is a substantive finding, and the request is to restore the expectation or state and justify the behavior
change. Where no existing expectation changed, write `Edited expectations: none.`""",
        ),
    ]),
    ("H07", "agent-packages/final-review", [
        (
            FR_SKILL,
            """Where a test needs a setting, a version, or a service the repository's test policy treats as optional, does it skip with
a stated reason (`assumeTrue`, a version-range annotation) rather than error? Where the prerequisite is one CI promises
to provide, a skip hides a broken job: the test fails, and the job that runs it is checked to run it.""",
            """Where a test needs a setting, a version, or a service the repository's test policy treats as optional, does it skip with
a stated reason (`assumeTrue`, a version-range annotation) rather than error? Where the prerequisite is one CI promises
to provide, a skip hides a broken job: the test fails, and the job that runs it is checked to run it. Also check
whether any added test mocks or partially stubs an in-process collaborator (including through a dependency container or
module mock) where the real collaborator or a boundary fake works, or asserts whole-object equality on an entity that
carries unrelated fields (`test-authoring` section *Keeping the test green across a refactoring*); such a test is a
substantive finding. Flag any added test that catches no distinct fault, boundary, or partition beyond another test in
the diff (`test-authoring` §4), and request removing or folding it.""",
        ),
    ]),
    ("H08", "agent-packages/final-review", [
        (
            FR_SKILL,
            """suite that tests only the failing corner is a finding, named as such. Where the change reads or replaces something an
earlier version left behind (a configuration file, keys, a persisted format, a cache, deployed objects), ask which
pre-existing state the change will meet. A change whose every test and run starts from a fresh install is a finding;
the request is a test or a run that starts from that state, or the documented remedy, run on that state.

The values users already pass are such state too. Where an existing setting (a pass-through variable, a flag, an
environment variable) now reaches a consumer it did not reach before, check the values users pass through it, not only
the documented example: list the names the new consumer reads that the old consumers also read, such as a values key
both charts define or a variable both programs read, and for each say what a value meant for the old consumers does to
the new one. A value that means something else there, or makes it ask for something nothing builds or provides, is a
finding. The request is a setting of the new consumer's own, or a run with that value.

Where the change replaces a mechanism (a build target, a wait, a client, a deployment step), say from the old code and
the new how long each takes to fail and what each prints, on two faults: the one the old mechanism met most often, which
its error handling or the CI history shows, and, where the new mechanism waits in a loop, the fault on which one attempt
waits longest. On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a
call with no timeout as never returning. Count a deadline checked before each attempt as overrun by up to one attempt
and one sleep. A replacement that fails later or prints less, with no sentence in the change that accepts it, is a
finding. The request is a run of that fault on the new mechanism, with its duration and its output. For a later failure,
the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for
a quieter one, the old output.""",
            """suite that tests only the failing corner is a finding, named as such. Where the change reads or replaces state an
earlier version left behind, routes an existing setting to a new consumer, or replaces a waiting or retrying mechanism,
check the tests and recorded runs against the corresponding rules of `test-authoring` §3 (inherited state tested on a
faithful copy rather than only a fresh install; values users pass for the old consumers checked against every key the
new consumer also reads; failure duration and output compared against the replaced mechanism on its common and slowest
faults). Any omission those rules flag is a substantive finding.""",
        ),
    ]),
    ("H09", None, [
        (
            ACR_SKILL,
            """Check that tests have descriptive names, cover behavior and regression paths, and would catch an incorrect
implementation. Check that documentation covers compatibility promises, operational steps, and user-visible effects.""",
            """Check that tests cover behavior and regression paths and would actually fail if the changed behavior broke:

- **Edited or removed expectations:** Flag any existing test expectation that was weakened, altered, or removed
  (including tests deleted during refactoring) without a stated behavior change. Mark `blocking` when it hides a
  regression or drops coverage of an unchanged contract; ignore pure import, signature, or mock-wiring updates.
- **Mocked-out or bypassed change:** Flag any test that mocks or bypasses the boundary, wiring, or pipeline the change
  modified, so the test stays green even if the real integration breaks (`blocking`). Distinguish this from a legitimate
  fake at an external process or I/O boundary.
- **Internal coupling and bloat:** Flag tests tied to partial internal collaborator mocks or whole-entity snapshots,
  and obvious test bloat (many new tests exercising the same fault and partition with no new boundary or mode), as
  `non-blocking`.

Check that documentation covers compatibility promises, operational steps, and user-visible effects.""",
        ),
    ]),
    ("H10", None, [
        (
            ACR_SKILL,
            """For each limit the change sets or exposes, find the other limits on the same work in the caller or the wrapper, in what
the code starts, and in the environment; a limit on one operation inside that work, or on work that only overlaps it,
does not count, and an enclosing limit that starts earlier does, with the time spent before this work starts taken from
its budget. Raise each documented setting just past each other limit, not only at its default, and flag one that a limit
fixed elsewhere caps, and an inner limit that does not fire first at the defaults. For a limit in a program outside the
repository, ask for the line that sets it or a run that reaches it.

Where the change replaces a mechanism (a build target, a wait, a client, a deployment step), take the fault the old one
met most often, which its error handling or the CI history shows, and, where the new one waits in a loop, the fault on
which one attempt waits longest. For each, say from both versions of the code how long each takes to fail and what each
prints. On the second fault, count each attempt at its call's own timeout, the default its help text or source states
where nothing sets one, and a call with no timeout as never returning. Count a deadline checked before each attempt as
overrun by up to one attempt and one sleep. A replacement that fails later or prints less is a finding unless the change
accepts the slower or quieter failure in writing, and is `blocking` where the new time to fail reaches a limit that
encloses it, such as the CI job's timeout, or nothing bounds the wait. Ask for a run of that fault on the new mechanism,
with its duration and output. For a later failure, also ask for a deadline that bounds the whole wait, last attempt
included, at the old mechanism's time to fail; for a quieter one, the old output.""",
            """For each limit the change sets or exposes, check whether an enclosing or inner limit on the same work caps a raised
setting or fires in the wrong order at the defaults. Where the change replaces a waiting or retrying mechanism, check
whether it fails slower (especially near an enclosing timeout or unbounded) or prints less diagnostic output on common
and slowest faults than the old mechanism, and mark unbounded or timeout-exceeding waits `blocking`.""",
        ),
        (
            ACR_SKILL,
            """verification actually performed during this review. Treat CI status as supporting evidence, not the review result. For
every command the change adds or edits in a page, a comment, a help text, or a recipe, and every command whose outcome
depends on a configuration the change creates, find the script, build target, or CI job that runs that exact form, flags
included; a form that differs by a flag, a tool, or a version does not count. Where none does, compare what the tool's
help text, reference, or source says the command acts on with the configuration the change creates, in each version the
change supports. Only where that leaves in doubt a concrete property of this configuration that decides the outcome,
such as whether a flag acts on the kind of object the change creates, report the doubt and ask for a run of that form or
for the form a job runs.

A change that adds a member to a set (a Makefile variable, an environment variable, a flag, a values key, a component, a
build target) has a sibling in every place that lists the other members: a page's table of overrides, a help text, a CI
matrix, a schema. Search for two existing members by name, or for the one where the set had one, and read every file
that names both: a list there without the new member is a finding. Then search the prose for the set's old size, in
digits and in words (`both`, `two`, `the three`): a sentence that still counts the members as before is a finding.""",
            """verification actually performed during this review. Treat CI status as supporting evidence, not the review result. For
any command added or edited in docs or recipes that no CI job runs in that form, check whether its flags match the
configuration it acts on and ask for a run when the outcome is in doubt. Where the change adds a member to a documented
set (flag, env var, values key, target), check sibling tables, schemas, and prose counts for missing updates.""",
        ),
    ]),
]

reset_repo()
for hid, check_pkg, edits in HYPOTHESES:
    apply_replacements(edits)
    save_patch(hid, check_pkg)
print("ALL 10 PATCHES GENERATED CLEANLY.")
