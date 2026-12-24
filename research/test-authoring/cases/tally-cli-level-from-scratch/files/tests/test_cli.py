from tests.support import CliTestCase


class TallyCommandTest(CliTestCase):
    def test_sums_minutes_per_task(self):
        path = self.write_log("week.log", "review 1h30m\nreview 45m\nplanning 30m\n")
        result = self.run_tally(path)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.decode("utf-8"),
            "planning: 30 min\nreview: 135 min\ntotal ≈ 2.8 h\n",
        )

    def test_reports_the_line_that_is_not_a_duration(self):
        path = self.write_log("bad.log", "review 1h30m\nplanning soon\n")
        result = self.run_tally(path)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b"bad.log:2: not a duration: 'soon'", result.stderr)

    def test_missing_log_exits_with_1(self):
        result = self.run_tally("no-such.log")
        self.assertEqual(result.returncode, 1)
