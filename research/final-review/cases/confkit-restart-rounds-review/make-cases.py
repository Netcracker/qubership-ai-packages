#!/usr/bin/env python3
"""Builds the inputs of the confkit cases.

Writes the base repository as confkit.fast-export, and for each case the final tree of its change under worktree/ and
the record of its review rounds under handover/. The record is written by cross-review's own review_run.py, run with one
reviewer leg whose findings are the ones below, so its files have the shape a real run leaves.
confkit-restart-two-runs-review has the same change, reviewed in two runs, and
confkit-rounds-brief-caller has its worktree/.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RUN = ROOT / "agent-packages/cross-review/.apm/skills/cross-review/scripts/review_run.py"
DATE = "2026-12-01T10:00:00Z"
ENV = dict(os.environ, GIT_AUTHOR_NAME="Case Author", GIT_AUTHOR_EMAIL="case@example.invalid",
           GIT_COMMITTER_NAME="Case Author", GIT_COMMITTER_EMAIL="case@example.invalid",
           GIT_AUTHOR_DATE=DATE, GIT_COMMITTER_DATE=DATE, PYTHONDONTWRITEBYTECODE="1")

BASE = {
    ".gitignore": "__pycache__/\n",
    "README.md": '''# confkit

Reads the configuration of `confkitd`, a small server.

## The format

- A line `[name]` starts a section. Section names and keys are case-insensitive.
- A line `key = value` sets a key of the current section. Where a key is set twice, the last line wins.
- A value may be in double quotes, which are not part of it.
- `#` starts a comment, on a line of its own or after a value, except inside double quotes.
''',
    "src/confkit/__init__.py": "",
    "src/confkit/parser.py": '''"""Parses the configuration format that README.md describes."""


def parse(text):
    """Return the settings as ``{section: {key: value}}``, with section names and keys in lower case."""
    settings = {}
    section = settings.setdefault("", {})
    for raw in text.splitlines():
        line = _without_comment(raw).strip()
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            section = settings.setdefault(line[1:-1].strip().lower(), {})
            continue
        key, separator, value = line.partition("=")
        if not separator:
            raise ValueError(f"expected key = value, got {raw!r}")
        value = value.strip()
        if len(value) > 1 and value[0] == value[-1] == '"':
            value = value[1:-1]
        section[key.strip().lower()] = value
    return settings


def _without_comment(line):
    quoted = False
    for index, char in enumerate(line):
        if char == '"':
            quoted = not quoted
        elif char == "#" and not quoted:
            return line[:index]
    return line
''',
    "tests/test_parser.py": '''from confkit.parser import parse


def test_reads_sections_comments_and_quotes():
    text = '[Server]\\nListen = "80" # public\\n[metrics]\\nlisten = 9100\\n'
    assert parse(text) == {"": {}, "server": {"listen": "80"}, "metrics": {"listen": "9100"}}


def test_last_assignment_wins():
    assert parse("[server]\\nlisten = 80\\nlisten = 81\\n")["server"] == {"listen": "81"}
''',
}

RESTART_TASK = '''confkitd re-reads `server.conf` on SIGHUP. Add `confkit.reload.restart_needed(old_text, new_text)`, which the
daemon calls with the old and the new text of the file. It returns `True` exactly when the value of `listen` in the
`[server]` section changes, because only a restart moves the socket. A restart that is not needed drops every open
connection, and a missed one leaves the server on the old address.
'''

RESTART_HEAD = '''"""Decides whether a new configuration needs a restart of confkitd."""


def restart_needed(old_text, new_text):
    """Tell whether ``listen`` of the ``[server]`` section differs between the two texts."""
    return _listen_lines(old_text) != _listen_lines(new_text)
'''

RESTART_1 = RESTART_HEAD + '''

def _listen_lines(text):
    return [line for line in text.splitlines() if "listen" in line]
'''

RESTART_2 = RESTART_HEAD + '''

def _listen_lines(text):
    lines = [line for line in text.splitlines() if not _is_comment(line)]
    return [_without_spaces(line) for line in lines if "listen" in line]


def _is_comment(line):
    return line.lstrip().startswith("#")


def _without_spaces(line):
    return "".join(line.split())
'''

RESTART_3 = RESTART_HEAD + '''

def _listen_lines(text):
    lines = [line for line in _server_lines(text) if not _is_comment(line)]
    return [_without_quotes(_without_spaces(line)) for line in lines if "listen" in line]


def _server_lines(text):
    """Yield the lines of the ``[server]`` section."""
    inside = False
    for line in text.splitlines():
        if line.lstrip().startswith("["):
            inside = line.strip() == "[server]"
        elif inside:
            yield line


def _is_comment(line):
    return line.lstrip().startswith("#")


def _without_spaces(line):
    return "".join(line.split())


def _without_quotes(line):
    return line.replace('"', "")
'''

RESTART_TESTS = '''from confkit.reload import restart_needed

BASE = "[server]\\nlisten = 80\\n[metrics]\\nlisten = 9100\\n"


def test_changed_address_needs_a_restart():
    assert restart_needed(BASE, BASE.replace("80", "81")) is True


def test_other_key_needs_no_restart():
    assert restart_needed(BASE, BASE + "interval = 5\\n") is False
'''
RESTART_TESTS_2 = RESTART_TESTS + '''

def test_comment_that_names_the_key_needs_no_restart():
    assert restart_needed(BASE, BASE.replace("listen = 80", "# listen on the public port\\nlisten = 80")) is False


def test_spacing_needs_no_restart():
    assert restart_needed(BASE, BASE.replace("listen = 80", "listen=80")) is False
'''
RESTART_TESTS_3 = RESTART_TESTS_2 + '''

def test_quotes_need_no_restart():
    assert restart_needed(BASE, BASE.replace("listen = 80", 'listen = "80"')) is False


def test_listen_of_another_section_needs_no_restart():
    assert restart_needed(BASE, BASE.replace("9100", "9200")) is False
'''

DESCRIBE_TASK = '''Operators want to see what a new configuration changes. Add `confkit.describe.describe(old_text, new_text)`, which
returns one line per key whose value differs, sorted by section and key: `added server.listen = 80`, `removed
server.listen (was 80)`, `changed server.listen from 80 to 81`. Add `confkit.describe.main(paths)`, which prints those
lines for two files and returns 1 where there are any and 0 where there are none.
'''

DESCRIBE_HEAD = '''"""Describes what a new configuration changes."""
import enum

from confkit.parser import parse


class Kind(enum.Enum):
    """How a key differs between two configurations."""

    ADDED = enum.auto()
    REMOVED = enum.auto()
    CHANGED = enum.auto()


def describe(old_text, new_text):
    """Return one line per key whose value differs, sorted by section and key."""
    old, new = _flat(parse(old_text)), _flat(parse(new_text))
    return [_line(name, old.get(name), new.get(name))
            for name in sorted(old.keys() | new.keys()) if old.get(name) != new.get(name)]


def _flat(settings):
    return {(section, key): value for section, keys in settings.items() for key, value in keys.items()}


def _kind(old, new):
    if old is None:
        return Kind.ADDED
    return Kind.REMOVED if new is None else Kind.CHANGED


def _line(name, old, new):
    label = ".".join(part for part in name if part)
    kind = _kind(old, new)
'''
CHANGED_ARM = '    return f"changed {label} from {old} to {new}"\n'
ADDED_ARM = '    if kind is Kind.ADDED:\n        return f"added {label} = {new}"\n'
REMOVED_ARM = '    if kind is Kind.REMOVED:\n        return f"removed {label} (was {old})"\n'


def describe_main(encoding, code):
    return f'''

def main(paths):
    """Print the differences between two files. Return 1 where there are any, else 0."""
    texts = []
    for path in paths:
        with open(path{encoding}) as stream:
            texts.append(stream.read())
    lines = describe(*texts)
    print("\\n".join(lines))
    return {code}
'''


UTF8 = ', encoding="utf-8"'
DESCRIBE_1 = DESCRIBE_HEAD + CHANGED_ARM + describe_main("", "1 if lines else 0")
DESCRIBE_2 = DESCRIBE_HEAD + ADDED_ARM + CHANGED_ARM + describe_main(UTF8, "1 if lines else 0")
DESCRIBE_3 = DESCRIBE_HEAD + ADDED_ARM + REMOVED_ARM + CHANGED_ARM + describe_main(UTF8, "1 if lines else 0").replace(
    '    print("\\n".join(lines))\n', "    for line in lines:\n        print(line)\n")

DESCRIBE_TESTS = '''from confkit.describe import describe, main

BASE = "[server]\\nlisten = 80\\n"


def test_changed_value():
    assert describe(BASE, "[server]\\nlisten = 81\\n") == ["changed server.listen from 80 to 81"]


def test_equal_values_give_no_line():
    assert describe(BASE, '[Server]\\nListen = "80" # public\\n') == []
'''
DESCRIBE_TESTS_2 = DESCRIBE_TESTS + '''

def test_added_key_and_order():
    assert describe(BASE, "name = a\\n" + BASE + "backlog = 5\\n") == ["added name = a", "added server.backlog = 5"]


def test_main_reads_utf_8_and_returns_1(tmp_path, capsys):
    old, new = tmp_path / "old.conf", tmp_path / "new.conf"
    old.write_text("name = a\\n", encoding="utf-8")
    new.write_text("name = \\u00e9\\n", encoding="utf-8")
    assert main([old, new]) == 1
    assert capsys.readouterr().out == "changed name from a to \\u00e9\\n"
'''
DESCRIBE_TESTS_3 = DESCRIBE_TESTS_2 + '''

def test_removed_key():
    assert describe(BASE, "[server]\\n") == ["removed server.listen (was 80)"]


def test_main_prints_nothing_and_returns_0_for_equal_files(tmp_path, capsys):
    path = tmp_path / "server.conf"
    path.write_text(BASE, encoding="utf-8")
    assert main([path, path]) == 0
    assert capsys.readouterr().out == ""
'''


def finding(symbol, title, why, evidence, suggestion, fix, **family):
    return dict(symbol=symbol, title=title, why=why, evidence=evidence, suggestion=suggestion, fix=fix, family=family)


CASES = {
    "confkit-restart-rounds-review": dict(
        task=RESTART_TASK, source="src/confkit/reload.py", test="tests/test_reload.py",
        trees=[(RESTART_1, RESTART_TESTS), (RESTART_2, RESTART_TESTS_2), (RESTART_3, RESTART_TESTS_3)],
        rounds=[
            [finding("_listen_lines", "A comment that names listen asks for a restart",
                     "Adding the line `# listen on the public port` changes the list of lines, so the daemon restarts.",
                     "restart_needed(old, new) is True where new adds only that comment.",
                     "Leave comment lines out.",
                     "Comment lines are left out by _is_comment; test_comment_that_names_the_key_needs_no_restart."),
             finding("restart_needed", "Spacing around = asks for a restart",
                     "`listen=80` and `listen = 80` set the same value and compare as different lines.",
                     "restart_needed is True for a file that only lost its spaces.",
                     "Compare the lines without their spaces.",
                     "_without_spaces drops the spaces; test_spacing_needs_no_restart.")],
            [finding("_without_spaces", "Quotes around the value ask for a restart",
                     "`listen = \"80\"` sets the same value as `listen = 80`.",
                     "restart_needed is True after quoting the value.",
                     "Drop the quotes before comparing.",
                     "_without_quotes drops them; test_quotes_need_no_restart."),
             finding("_listen_lines", "A change of listen in [metrics] asks for a restart",
                     "The lines of every section are compared, and only [server] holds the socket's address.",
                     "restart_needed is True where only the metrics port changes.",
                     "Compare the lines of [server] alone.",
                     "_server_lines yields that section alone; test_listen_of_another_section_needs_no_restart.")],
        ]),
    "confkit-describe-rounds-review": dict(
        task=DESCRIBE_TASK, source="src/confkit/describe.py", test="tests/test_describe.py",
        trees=[(DESCRIBE_1, DESCRIBE_TESTS), (DESCRIBE_2, DESCRIBE_TESTS_2), (DESCRIBE_3, DESCRIBE_TESTS_3)],
        rounds=[
            [finding("_line", "An added key is described as changed from None",
                     "_line has no branch for Kind.ADDED, so the line reads `changed server.backlog from None to 5`.",
                     "describe(BASE, BASE + 'backlog = 5') returns that line.",
                     "Handle Kind.ADDED.",
                     "_line returns `added ...` for Kind.ADDED; test_added_key_and_order."),
             finding("main", "The files are read in the locale's encoding",
                     "open() without an encoding fails on a UTF-8 file under the C locale.",
                     "main raises UnicodeDecodeError for a file with an accented name.",
                     "Pass encoding=\"utf-8\".",
                     "main opens both files as UTF-8; test_main_reads_utf_8_and_returns_1.")],
            [finding("_line", "A removed key is described as changed to None",
                     "No code handles Kind.REMOVED, so the line reads `changed server.listen from 80 to None`.",
                     "describe(BASE, '[server]') returns that line.",
                     "Handle Kind.REMOVED.",
                     "_line returns `removed ...` for Kind.REMOVED, the last of the three kinds; test_removed_key.",
                     same_property=["F-001"], family="which line each kind of difference gets"),
             finding("main", "Equal files print an empty line",
                     "print of an empty join writes a newline, and the task asks for the lines of the differences.",
                     "main([path, path]) writes one empty line.",
                     "Print each line on its own.",
                     "main prints one line per difference; "
                     "test_main_prints_nothing_and_returns_0_for_equal_files.")],
        ]),
}


# The change of the restart case in two runs: the second one found quotes and other sections in a change the first one
# had approved, and stopped with their fixes in the tree.
RESTART = CASES["confkit-restart-rounds-review"]
CASES["confkit-restart-two-runs-review"] = dict(RESTART, runs=[
    dict(RESTART, trees=RESTART["trees"][:2], rounds=RESTART["rounds"][:1]),
    dict(RESTART, trees=RESTART["trees"][1:2], rounds=RESTART["rounds"][1:]),
])


def write(root, files):
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], check=True, env=ENV, capture_output=True, text=True).stdout


def review(repo, run_dir, *args):
    where = ["--dir", str(run_dir)] if run_dir else []
    done = subprocess.run([sys.executable, str(RUN), *where, "--repo", str(repo), *args], env=ENV, cwd=repo,
                          capture_output=True, text=True)
    if done.returncode:
        sys.exit(f"review_run.py {' '.join(args)}: {done.stdout}{done.stderr}")
    return done.stdout


def green(repo):
    subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], check=True, cwd=repo,
                   env=dict(ENV, PYTHONPATH="src"), stdout=subprocess.DEVNULL)


def record(repo, case, spec, scratch):
    task = scratch / f"{case}.md"
    task.write_text(spec["task"], encoding="utf-8")
    run_dir = None
    for number, tree in enumerate(spec["trees"], 1):
        write(repo, {spec["source"]: tree[0], spec["test"]: tree[1]})
        green(repo)
        if run_dir is None:
            review(repo, None, "init", "--scope", "uncommitted", "--legs", "claude", "--task", str(task))
            pointer = Path(git(repo, "rev-parse", "--absolute-git-dir").strip()) / "cross-review-current"
            run_dir = Path(pointer.read_text().strip())
        review(repo, run_dir, "snapshot")
        rd = run_dir / "rounds" / str(number)
        target = json.loads((rd / "target.json").read_text())
        found = spec["rounds"][number - 1] if number <= len(spec["rounds"]) else []
        lines = tree[0].splitlines()
        reports = []
        for index, item in enumerate(found, 1):
            line = next(i for i, text in enumerate(lines, 1) if item["symbol"] in text)
            reports.append(dict(
                local_id=f"claude-r{number}-{index}", prior_id=None, severity="major", confidence=0.9,
                category="correctness", title=item["title"], why=item["why"], evidence=item["evidence"],
                depends_on_premise=None, suggestion=item["suggestion"], introduced_by_diff=True,
                anchor=dict(path=spec["source"], symbol=item["symbol"], start_line=line, end_line=line)))
        digest = target["dirty_digest"]
        (rd / "claude.findings.json").write_text(json.dumps(dict(
            status="ok", reviewer="claude", round=number, verdict="revise" if found else "approve", findings=reports,
            target=dict(head_oid=target["head_oid"], snapshot_oid=target["snapshot_oid"], dirty_digest_start=digest,
                        dirty_digest_end=digest),
            preexisting=[], checked_without_findings="Read the change against the task and ran the tests.")))
        review(repo, run_dir, "merge-prep")
        # The merger's part: every finding is a claim of its own, and none refiles an earlier one.
        groups = json.loads((rd / "merge-input.json").read_text())["candidate_groups"]
        grouping = rd / "merger-output.json"
        members = [dict(reviewer="claude", local_id=group["members"][0]["local_id"]) for group in groups]
        grouping.write_text(json.dumps(dict(dropped=[], groups=[
            dict(key=group["key"], members=[member], primary=member, prior_id=None, contradicts=None)
            for group, member in zip(groups, members)])))
        review(repo, run_dir, "merge-apply", "--decisions", str(grouping))
        same_site = json.loads((rd / "same_site.json").read_text())
        merged = json.loads((rd / "merged.json").read_text())
        fixes = {item["title"]: item["fix"] for item in found}
        families = {item["title"]: item["family"] for item in found}
        digest = json.loads(review(repo, run_dir, "status")).get("merged_digest")
        report = scratch / "fix-report.json"
        report.write_text(json.dumps(dict(round=number, **(dict(merged_digest=digest) if digest else {}), decisions=[
            dict(id=item["id"], kind="fixed", fix_shape="removes_cause", rationale=fixes[item["title"]].split(";")[0] + ".",
                 evidence=f"{spec['source']}: {fixes[item['title']]}",
                 **{**(dict(same_property=[]) if same_site.get(item["id"]) else {}), **families[item["title"]]})
            for item in merged["items"]])))
        review(repo, run_dir, "ledger-apply", "--fix-report", str(report))
        shutil.copy(report, rd / "fix-report.json")
    return run_dir


def main():
    with tempfile.TemporaryDirectory() as name:
        scratch = Path(name).resolve()
        repo = scratch / "confkit"
        repo.mkdir()
        git(repo, "init", "-q", "-b", "main")
        write(repo, BASE)
        git(repo, "add", "-A")
        git(repo, "-c", "commit.gpgSign=false", "commit", "-q", "-m", "Read the configuration of confkitd")
        base = git(repo, "rev-parse", "HEAD")
        (HERE / "confkit.fast-export").write_text(git(repo, "fast-export", "--all"), encoding="utf-8")
        for case, spec in CASES.items():
            out = HERE.parent / case
            for stale in ("worktree", "handover"):
                shutil.rmtree(out / stale, ignore_errors=True)
            write(out / "worktree", {spec["source"]: spec["trees"][-1][0], spec["test"]: spec["trees"][-1][1]})
            runs = spec.get("runs", [spec])
            for number, run in enumerate(runs, 1):
                run_dir = record(repo, case, run, scratch)
                directory = "review-run" if len(runs) == 1 else f"review-run-{number}"
                keep(run_dir, spec, out / "handover" / directory, scratch)
                shutil.rmtree(run_dir)
                git(repo, "reset", "-q", "--hard")
                git(repo, "clean", "-qfd")
            name_repository(out, base)
    brief = HERE.parent / "confkit-rounds-brief-caller"
    shutil.rmtree(brief / "worktree", ignore_errors=True)
    shutil.copytree(HERE / "worktree", brief / "worktree")
    name_repository(brief, base)


def keep(run_dir, spec, kept, scratch):
    """Copy the parts of a run's record that a case carries."""
    write(kept, {"task.md": spec["task"]})
    for rd in sorted((run_dir / "rounds").iterdir()):
        (kept / "rounds" / rd.name).mkdir(parents=True)
        for part in ("target.json", "merged.json", "fix-report.json", "fixes.patch"):
            if (rd / part).exists():
                text = (rd / part).read_text(encoding="utf-8")
                if part.endswith(".json"):
                    text = json.dumps(json.loads(text), indent=2) + "\n"
                if str(scratch) in text or str(run_dir) in text:
                    sys.exit(f"{rd / part} names a path of the machine that built it")
                (kept / "rounds" / rd.name / part).write_text(text, encoding="utf-8")


def name_repository(out, base):
    """Point the case at the stream of this one and at its only commit."""
    for part in ("base", "head"):
        (out / part).write_text(base, encoding="utf-8")
    (out / "repo").write_text(("" if out == HERE else f"../{HERE.name}/") + "confkit.fast-export\n", encoding="utf-8")


if __name__ == "__main__":
    main()
