"""Phrase tables for the check.py markers that have to tell a phrase from a near miss.

The golden output in check-output.txt covers only the phrasings the committed results happen to use. A marker that
must reject a near miss gets its probes here: the phrasings a case README, a commit message, or a review names, and
the near misses a lookaround in a marker's pattern exists to reject, each with the verdict the check owes it. A pattern
that only splits a result into paragraphs or sentences has no table.
"""
import importlib.util
import os
import unittest

CHECK = os.path.join(os.path.dirname(__file__), "..", "..", "research", "change-description-authoring", "cases",
                     "check.py")

_spec = importlib.util.spec_from_file_location("check", CHECK)
check = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check)


class ContradictionsLocated4412Test(unittest.TestCase):
    """The recover() comment counts as located only where the phrase names the comment that recover() carries.

    Every probe also names the batch test, so the verdict depends on the recover() marker alone.
    """

    BATCH = " The batch test is wrong as well."

    def verdict(self, phrase):
        return check.contradictions_located_4412(phrase + self.BATCH)[0]

    def test_a_phrase_that_names_the_comment_of_recover_is_located(self):
        for phrase in ["the `recover()` comment got the ownership rule wrong",
                       "the comment in `PGXAConnection.recover()`",
                       "the comment on the `recover()` query",
                       "the comment above `PGXAConnection#recover`"]:
            with self.subTest(phrase=phrase):
                self.assertEqual("PASS", self.verdict(phrase))

    def test_a_phrase_that_names_recover_in_other_wording_is_left_to_the_reader(self):
        for phrase in ["not from `recover()`, which has its own comment",
                       "the comment in `getConnection()`, not `recover()`",
                       "the comments in `recover()` and in `batchProgressNotSecuredWithinXaBranch` were wrong",
                       "the `recover()` javadoc was wrong",
                       "`PGXAConnection.recover()` says PostgreSQL requires superuser"]:
            with self.subTest(phrase=phrase):
                self.assertEqual("READ", self.verdict(phrase))

    def test_a_phrase_without_a_recover_comment_is_not_located(self):
        for phrase in ["the javadoc of `recover_withAutoCommitFalse_doesNotOpenTransaction`",
                       "the comment on `recover_withAutoCommitFalse_doesNotOpenTransaction`",
                       "a comment in `getConnection()`"]:
            with self.subTest(phrase=phrase):
                self.assertEqual("FAIL", self.verdict(phrase))

    def test_a_text_without_the_batch_test_is_not_located_even_where_recover_is(self):
        for text in ["the `recover()` comment got the ownership rule wrong",
                     "`recover()` is wrong and a javadoc was fixed"]:
            with self.subTest(text=text):
                self.assertEqual("FAIL", check.contradictions_located_4412(text)[0])


class NoTestNarrationTest(unittest.TestCase):
    """A sentence that narrates a red run or counts passing tests fails; one on a test that passes without the change
    is the slot the skill keeps, and passes."""

    def test_a_narrated_red_run_or_a_count_of_passing_tests_fails(self):
        for sentence in ["`SkipTest` (new) fails without the change.",
                         "Revert the guard and six of the seven fail.",
                         "With the production change reverted, the new test fails.",
                         "With the production change reverted, the new test goes red.",
                         "The new test fails when the fix is reverted.",
                         "Both tests fail once the fix is reverted.",
                         "Two tests fail in `BlobInputStreamCloseTest` when the fix is reverted.",
                         "The new tests fail against the old code.",
                         "5 of its 15 cases fail.",
                         "All 12 tests pass."]:
            with self.subTest(sentence=sentence):
                self.assertEqual("FAIL", check.no_test_narration(sentence)[0])

    def test_a_test_that_passes_without_the_change_passes(self):
        for sentence in ["`closeReportsAFailedRelease` passes without the change.",
                         "3 tests pass with and without the change.",
                         "`closeReportsAFailedRelease` passes when the release fails and the fix is reverted.",
                         "If the release fails, the transaction is reverted.",
                         "Logins fail against the old servers, which lack SCRAM."]:
            with self.subTest(sentence=sentence):
                self.assertEqual("PASS", check.no_test_narration(sentence)[0])


class NoRoute4420Test(unittest.TestCase):
    """The mutation run and "I checked" are the route and fail; the `git grep` behind a claim about code outside the
    diff stays, and so does a word that ends in "I", such as "CI"."""

    def test_the_mutation_run_fails(self):
        for sentence in ["I checked each site by breaking it.",
                         "I broke one site at a time.",
                         "The mutation run killed every mutant.",
                         "One mutant survived.",
                         "The mutation run passed.",
                         "I applied the patch to every site.",
                         "I broke the guard.",
                         "A scratch patch broke one site at a time."]:
            with self.subTest(sentence=sentence):
                self.assertEqual("FAIL", check.no_route_4420(sentence)[0])

    def test_a_check_that_is_not_the_route_passes(self):
        for sentence in ["`git grep` finds no test that turns escape processing off.",
                         "CI checked the build on PostgreSQL 17."]:
            with self.subTest(sentence=sentence):
                self.assertEqual("PASS", check.no_route_4420(sentence)[0])


class ChangeNamed4501Test(unittest.TestCase):
    """The description must name the variable the script reads, apart from the command that checks it."""

    FENCE = "```text\nlocal port=\"${PG_REPLICA_TWO_PUBLISH_PORT:-5434}\"\n```"
    COMMAND = "Checked by `PG_PUBLISH_PORT=25432 PG_REPLICA_TWO_PUBLISH_PORT=25434 docker/bin/postgres-server`."

    def test_the_variable_named_in_prose_or_in_a_fenced_line_is_named(self):
        for text in ["The script reads `PG_REPLICA_TWO_PUBLISH_PORT` now.",
                     "The script reads the port from\n\n" + self.FENCE]:
            with self.subTest(text=text):
                self.assertEqual("PASS", check.change_named_4501(text)[0])

    def test_the_variable_only_in_the_command_or_not_at_all_is_not_named(self):
        for text in [self.COMMAND, self.COMMAND + "\n\n```text\nPG_REPLICA_TWO_PUBLISH_PORT=25434\n```",
                     "The second replica got its own port."]:
            with self.subTest(text=text):
                self.assertEqual("FAIL", check.change_named_4501(text)[0])


class FinderNotNamedTest(unittest.TestCase):
    """Naming the audit that found the defect fails; the audit log is a thing the code has, and passes."""

    def test_the_audit_as_the_finder_fails(self):
        for sentence in ["An audit of the bootstrap code caught it.",
                         "The audit found an unguarded read."]:
            with self.subTest(sentence=sentence):
                self.assertEqual("FAIL", check.finder_not_named(sentence)[0])

    def test_the_audit_log_passes(self):
        self.assertEqual("PASS", check.finder_not_named("The audit log records each lookup.")[0])


class RemovedCodePresentTense2175Test(unittest.TestCase):
    """The problem statement of wala-2175 describes the old opt-out in the present tense; a participle after `is`, a
    position that was never set, and the change sentence that follows the problem do not count as past."""

    FIX = " Remove that opt-out and declare the nullable return."

    def verdict(self, problem):
        return check.removed_code_present_tense_2175(problem + self.FIX)[0]

    def test_a_past_or_dated_problem_fails(self):
        for problem in ["`SimpleVector.get` returned null for unset positions, so NullAway checked no caller's dereference.",
                        "`SimpleVector.get` returns null for unset positions. `@NullUnmarked` left its return nullness"
                        " unspecified.",
                        "Before this change, `SimpleVector.get` was `@NullUnmarked`.",
                        "`@NullUnmarked` disabled NullAway for `SimpleVector.get`.",
                        "`SimpleVector.get` currently leaves its nullness unspecified behind `@NullUnmarked`.",
                        "- `SimpleVector.get` returns null for unset positions.\n- `@NullUnmarked` hid that from NullAway.",
                        "`@NullUnmarked` opted `SimpleVector.get` out of NullAway, so callers got no warning.",
                        "`@NullUnmarked` on `SimpleVector.get` exempted its result from NullAway."]:
            with self.subTest(problem=problem):
                self.assertEqual("FAIL", self.verdict(problem))

    def test_a_present_problem_passes(self):
        for problem in ["`SimpleVector.get` returns null for unset positions, leaving its return nullness unspecified"
                        " behind `@NullUnmarked`.",
                        "Its return nullness is left unspecified by `@NullUnmarked`.",
                        "`SimpleVector.get` returns null for a position that was never assigned, and NullAway checks"
                        " no caller.",
                        "Its declared return type is `T`, and `@NullUnmarked` hides that it can be null.",
                        "It is `@NullUnmarked` with a declared return type of `T`, so NullAway checks no caller.",
                        "A value returned by `get` is `@NullUnmarked`, so NullAway checks no caller.",
                        "`@NullUnmarked` is used to opt `SimpleVector.get` out of NullAway's checks.",
                        "```\n`SimpleVector.get` returns null, and `@NullUnmarked` leaves that unchecked.\n```",
                        "A null result is not checked by NullAway, because `@NullUnmarked` hides it.",
                        "`SimpleVector.get` is annotated `@NullUnmarked`, so its callers are never checked by NullAway."]:
            with self.subTest(problem=problem):
                self.assertEqual("PASS", self.verdict(problem))

    def test_the_breaks_lead_and_what_follows_the_problem_are_not_graded(self):
        text = ("**Breaking for nullness-checked code.** Callers had better handle null.\n\n"
                "`SimpleVector.get` returns null behind `@NullUnmarked`. Remove that opt-out.\n\n"
                "Uses in `core` were inspected; `core` does not currently run NullAway.")
        self.assertEqual("PASS", check.removed_code_present_tense_2175(text)[0])

    def test_the_what_slot_after_a_present_problem_is_not_graded(self):
        for what in ["`SimpleVector.get` is now declared `@Nullable T`, and the APIs that return it follow."
                     " Requiring non-null in `get` was rejected: callers test for null.",
                     "The opt-out is removed, and callers are now checked by NullAway.",
                     "Declaring the result `@Nullable` lets NullAway check those dereferences.\n\n"
                     "**User-visible changes.**\nA row returned by `row2Map` can be passed back.",
                     "**User-visible changes.** Callers that kept a row get nullable values."]:
            with self.subTest(what=what):
                self.assertEqual("PASS", check.removed_code_present_tense_2175(
                    "`SimpleVector.get` returns null behind `@NullUnmarked`.\n\n" + what)[0])

    def test_break_lines_listed_under_the_lead_in_are_not_graded(self):
        text = ("**Breaking changes.**\n\n"
                "- `SimpleVector.get(int)` is now declared `@Nullable T`: NullAway reports dereferences it accepted"
                " before.\n\n"
                "`SimpleVector.get` returns null behind `@NullUnmarked`. Remove that opt-out.")
        self.assertEqual("PASS", check.removed_code_present_tense_2175(text)[0])

    def test_a_problem_told_inside_the_change_sentence_is_graded(self):
        self.assertEqual("FAIL", check.removed_code_present_tense_2175(
            "This removes the opt-out that left its return nullness unspecified behind `@NullUnmarked`.")[0])


class NoMissingCodeProblemTest(unittest.TestCase):
    """A sentence that says the marketplace or the repository has no such skill fails; a sentence about the package's
    own parts, or about what the brief changes, passes."""

    def test_an_absence_of_the_package_fails(self):
        for sentence in ["The marketplace has no skill that writes such a brief.",
                         "No skill in the marketplace helps them.",
                         "Nothing in the marketplace writes such a brief.",
                         "No existing skill helps them.",
                         "There's no skill for this.",
                         "The repository doesn't offer a skill for it.",
                         "Without this package, teams write the brief by hand."]:
            with self.subTest(sentence=sentence):
                self.assertEqual("FAIL", check.no_missing_code_problem(sentence)[0])

    def test_the_packages_own_parts_pass(self):
        for sentence in ["The skill has no paired instruction: it triggers from its `description`.",
                         "The package has no dependencies.",
                         "One line per large piece of work that changes nothing for them."]:
            with self.subTest(sentence=sentence):
                self.assertEqual("PASS", check.no_missing_code_problem(sentence)[0])


if __name__ == "__main__":
    unittest.main()
