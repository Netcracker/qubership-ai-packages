"""Tests for scripts/check_case_results.py.

Run them through `make test`.
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import textwrap
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts/check_case_results.py"

_spec = importlib.util.spec_from_file_location("check_case_results", SCRIPT)
assert _spec is not None and _spec.loader is not None
checker = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(checker)
Problem = checker.Problem

PAIRS = [("opus", "medium"), ("sonnet", "medium"), ("gpt-6.2-sol", "high")]

TABLE = textwrap.dedent("""\
    Some text.

      | Model | Harness | `--model` | `--effort` | Use |
      | --- | --- | --- | --- | --- |
      | Opus | `claude` | `opus` | `medium` | Target |
      | sol | `codex` | `gpt-6.2-sol` | `high` | Target |
      | Haiku | `claude` | `haiku` | `medium` | Iteration |

      The Codex names are the current models of each class.
    """)


def case(name: str, *result_dirs: str) -> list[str]:
    """Return the tracked paths of a case under research/demo/cases/ with one run.txt in each result directory."""
    root = f"research/demo/cases/{name}"
    return [f"{root}/prompt.md", f"{root}/README.md"] + [f"{root}/{d}/result.run.txt" for d in result_dirs]


class ReadPairsTest(unittest.TestCase):
    def test_the_pairs_are_the_model_and_effort_of_the_target_rows(self):
        self.assertEqual([("opus", "medium"), ("gpt-6.2-sol", "high")], checker.read_pairs(TABLE))

    def test_a_file_without_the_table_is_refused(self):
        with self.assertRaises(ValueError):
            checker.read_pairs("| Model | `--effort` | Use |\n| --- | --- | --- |\n| Opus | `medium` | Target |\n")

    def test_a_row_with_a_missing_cell_is_refused(self):
        with self.assertRaises(ValueError):
            checker.read_pairs("| `--model` | `--effort` | Use |\n| --- | --- | --- |\n| `opus` | `medium` |\n")


class SupersededTest(unittest.TestCase):
    def test_a_directory_of_the_model_without_its_target_effort_is_reported_only_beside_a_target_directory(self):
        paths = (case("alias", "opus-medium", "opus", "sonnet")
                 + case("full-id", "opus-medium", "claude-opus-5-5", "claude-haiku-5-5")
                 + case("earlier-version", "sonnet-medium", "claude-sonnet-5")
                 + case("other-effort", "opus-medium", "opus-high")
                 + case("legacy-only", "opus", "claude-opus-5-5", "opus-high")
                 + case("codex-beside-legacy", "gpt-6.2-sol-high", "opus"))

        self.assertEqual(
            [
                Problem("research/demo/cases/alias", "superseded", ("opus-medium",), ("opus",)),
                Problem("research/demo/cases/earlier-version", "superseded", ("sonnet-medium",),
                        ("claude-sonnet-5",)),
                Problem("research/demo/cases/full-id", "superseded", ("opus-medium",), ("claude-opus-5-5",)),
                Problem("research/demo/cases/other-effort", "superseded", ("opus-medium",), ("opus-high",)),
            ],
            [p for p in checker.find_problems(paths, PAIRS, base_paths=paths) if p.kind == "superseded"],
        )

    def test_a_fixture_arm_is_reported_only_beside_a_target_directory_of_the_same_arm_and_model(self):
        paths = (case("same-arm", "results/with-skill-opus-medium/trial-1",
                      "results/with-skill-claude-opus-5-5/trial-1",
                      "results/without-skill-claude-opus-5-5/trial-1",
                      "results/with-skill-sonnet/trial-1")
                 + case("other-arm", "results/with-skill-opus-medium/trial-1", "results/without-skill-opus/trial-1"))

        self.assertEqual(
            [Problem("research/demo/cases/same-arm", "superseded", ("results/with-skill-opus-medium",),
                     ("results/with-skill-claude-opus-5-5",))],
            checker.find_problems(paths, PAIRS),
        )


class UntabledTest(unittest.TestCase):
    def test_an_added_directory_whose_pair_is_not_a_target_row_is_reported(self):
        paths = case("efforts", "opus-high", "gpt-6.2-sol-high", "claude-sonnet-5", "haiku-medium",
                     "results/with-skill-sonnet-xhigh/trial-1")

        self.assertEqual(
            [
                Problem("research/demo/cases/efforts", "untabled", ("haiku-medium",)),
                Problem("research/demo/cases/efforts", "untabled", ("opus-high",)),
                Problem("research/demo/cases/efforts", "untabled", ("results/with-skill-sonnet-xhigh",)),
            ],
            checker.find_problems(paths, PAIRS),
        )

    def test_a_directory_that_existed_at_the_base_is_not_reported_after_the_table_changes(self):
        base = case("kept", "opus-high")
        paths = case("kept", "opus-high") + case("added", "opus-high")

        self.assertEqual([Problem("research/demo/cases/added", "untabled", ("opus-high",))],
                         checker.find_problems(paths, PAIRS, base_paths=base))


class ResultDirsTest(unittest.TestCase):
    def test_only_children_of_a_case_that_hold_a_run_file_are_result_directories(self):
        paths = case("one", "opus-medium/trial-1", "results/with-skill-opus-medium/trial-1") + [
            "research/demo/cases/one/notes-high/notes.md",
            "research/demo/cases/one/run.txt",
            "research/demo/README.md",
            "research/demo/opus-high/result.run.txt",
        ]

        self.assertEqual({"research/demo/cases/one": {"opus-medium", "results/with-skill-opus-medium"}},
                         checker.result_dirs(paths))


class MainTest(unittest.TestCase):
    def test_a_repository_with_a_legacy_directory_beside_its_successor_fails_naming_both(self):
        with TemporaryDirectory() as tmp:
            repo = Path(tmp)
            files = {
                "agent-packages/AGENTS.md": TABLE,
                **{path: "x\n" for path in case("one", "opus-medium", "opus")},
            }
            for path, text in files.items():
                (repo / path).parent.mkdir(parents=True, exist_ok=True)
                (repo / path).write_text(text)
            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            subprocess.run(["git", "add", "-A"], cwd=repo, check=True)

            result = subprocess.run([sys.executable, str(SCRIPT)], cwd=repo, capture_output=True, text=True)

        self.assertEqual(1, result.returncode, result.stderr)
        self.assertIn("research/demo/cases/one: opus-medium/ supersedes opus/ of the same model. Delete opus/ in the"
                      " commit that adds opus-medium/", result.stderr)


if __name__ == "__main__":
    unittest.main()
