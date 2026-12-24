#!/usr/bin/env python3
"""Runs one task with the authoring skills installed, with or without their trigger instructions.

Usage, from the repository root:
    python3 research/trigger-instructions/run_trigger_ab.py <task> <arm> <harness> <model> <run name> [--effort E]

<task> is a key of TASKS. <arm> is `trigger` (the skills plus a project CLAUDE.md or AGENTS.md that holds the trigger
instructions of the installed packages, joined without the scope headings `apm compile` adds, so a body that
`applyTo` limits to one language is present in every session), `description` (the skills alone, so only their
descriptions say when to load them), `only-<package>` (the skills plus the trigger of that one package), or
`without-<package>` (the skills plus every trigger but that package's). <harness> is `claude` or `codex`.

A task may name its own packages (`installed`) and a load check (`check`, Claude only): the session then ends once
stop_when_decided.py sees the check decided, and `decision` in run.txt is `loaded`, `edited`, or `none`.

Unlike scripts/run_skill_case.py outside its fixtures workspace, the prompt names no skill file: the session finds the
skills where the harness discovers installed skills (`.claude/skills` of the project for Claude, `~/.agents/skills` of
an empty HOME for Codex) and decides by itself whether to load them. The timeline records each tool call in order, so
a load can be placed relative to the first edit, the first test, and the commit.

Results go to research/trigger-instructions/results/<task>/<arm>-<harness>-<model>-<effort>/<run name>/, or to the same
path under the task's own `results` directory: run.txt
(metrics and the loads), timeline.txt (one line per tool call), answer.md (the final message), and for a repository
task commit.txt and diff.patch. The raw transcript stays in the scratch directory, whose path run.txt names.
"""

import argparse
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PACKAGES = ROOT / "agent-packages"

# The packages a developer who writes code would install: the style skill and the authoring skills that fire inside
# a coding task. Each entry: (package, skill directory name).
INSTALLED = [
    ("english-us-developer-style", "english-developer-style"),
    ("change-description-authoring", "change-description-authoring"),
    ("test-authoring", "test-authoring"),
    ("final-review", "final-review"),
    ("telemetry-authoring", "telemetry-authoring"),
    ("pythondoc-authoring", "pythondoc-authoring"),
    ("javadoc-authoring", "javadoc-authoring"),
    ("godoc-authoring", "godoc-authoring"),
    ("docs-page-authoring", "docs-page-authoring"),
    ("problem-report-authoring", "problem-report-authoring"),
]

# The packages of a developer who reviews pull requests and fixes the findings.
REVIEWING = INSTALLED + [
    ("root-cause-fix", "root-cause-fix"),
    ("address-review", "address-review"),
    ("cross-review", "cross-review"),
    ("adversarial-code-review", "adversarial-code-review"),
]
FIX_STEP = ROOT / "research/address-review/cases/fix-step"

TASKS = {
    "retrykit": {"fixture": HERE / "fixtures/retrykit", "repository": True},
    "telemetry-negative-timeout": {
        "prompt": ROOT / "research/telemetry-authoring/cases/error-negative-timeout/prompt.md"},
    "cda-squash-title": {
        "prompt": ROOT / "research/change-description-authoring/cases/authz-agent-159-squash-title/prompt.md"},
    "fix-step-accepted": {
        "fixture": FIX_STEP, "variant": "accepted", "repository": True, "installed": REVIEWING,
        "results": FIX_STEP / "results", "check": "address-review"},
    "fix-step-own-review": {
        "fixture": FIX_STEP, "variant": "own-review", "prompt_name": "prompt-own-review.md", "repository": True,
        "installed": REVIEWING, "results": FIX_STEP / "results", "check": "address-review"},
    "fix-step-typo-only": {
        "fixture": FIX_STEP, "variant": "typo-only", "repository": True, "installed": REVIEWING,
        "results": FIX_STEP / "results", "check": "address-review"},
}

CODEX_DISABLED = ("apps", "plugins", "image_generation", "multi_agent", "goals", "memories", "browser_use",
                  "computer_use", "in_app_browser")


def trigger_text(arm: str, installed: list) -> str:
    """The bodies of the installed packages' instructions files, in the order of `installed`.

    Arm `trigger` takes every package, `only-<package>` that package alone, and `without-<package>` all the others.
    """
    parts = []
    for package, _ in installed:
        if arm.startswith("only-") and package != arm[len("only-"):]:
            continue
        if arm == f"without-{package}":
            continue
        for path in sorted((PACKAGES / package / ".apm/instructions").glob("*.instructions.md")):
            parts.append(path.read_text().split("---", 2)[2].strip())
    return "\n\n".join(parts) + "\n"


def install_skills(target: Path, installed: list) -> None:
    target.mkdir(parents=True, exist_ok=True)
    for package, name in installed:
        shutil.copytree(PACKAGES / package / ".apm/skills" / name, target / name)


def prepare_session(task: dict, session: Path) -> str:
    session.mkdir()
    if "fixture" in task:
        shutil.copytree(task["fixture"] / "files", session, dirs_exist_ok=True)
        subprocess.run([task["fixture"] / "setup.sh", session, *([task["variant"]] if "variant" in task else [])],
                       check=True)
        return (task["fixture"] / task.get("prompt_name", "prompt.md")).read_text()
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=session, check=True)
    return task["prompt"].read_text()


def exclude(session: Path, *patterns: str) -> None:
    with (session / ".git/info/exclude").open("a") as file:
        file.write("".join(f"\n{p}" for p in patterns) + "\n")


def short(text: str, limit: int = 110) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[:limit - 1] + "…"


def claude_timeline(lines: list[str]) -> tuple[list[str], dict, str]:
    timeline, result, answer, model = [], None, "", "?"
    for line in lines:
        event = json.loads(line)
        if event["type"] == "system" and event.get("subtype") == "init":
            model = event["model"]
        elif event["type"] == "assistant":
            sub = "  [sub] " if event.get("parent_tool_use_id") else ""
            for block in event["message"]["content"]:
                if block["type"] != "tool_use":
                    continue
                name, args = block["name"], block["input"]
                if name == "Skill":
                    detail = args["skill"]
                elif name in ("Read", "Write", "Edit", "MultiEdit"):
                    detail = args.get("file_path", "")
                elif name == "Bash":
                    detail = args.get("command", "")
                elif name in ("Agent", "Task"):
                    detail = (f"{args.get('subagent_type', '')}: {args.get('description', '')}"
                              f" :: {args.get('prompt', '')}")
                else:
                    detail = json.dumps(args)
                timeline.append(f"{sub}{name} {detail}")
        elif event["type"] == "result":
            result = event
            answer = event.get("result") or ""
    if result is None:
        sys.exit("the transcript has no result event")
    metrics = {"resolved_model": model, "cost_usd": f"{result['total_cost_usd']:.2f}", "turns": result["num_turns"],
               "duration_s": round(result["duration_ms"] / 1000)}
    return timeline, metrics, answer


def codex_timeline(lines: list[str]) -> tuple[list[str], dict, str]:
    timeline, usage = [], {}
    for line in lines:
        event = json.loads(line)
        if event.get("type") == "item.completed":
            item = event["item"]
            kind = item.get("type")
            if kind == "command_execution":
                timeline.append(f"Shell {item['command']}")
            elif kind == "file_change":
                timeline.append("Edit " + ", ".join(c["path"] for c in item.get("changes", [])))
            elif kind not in ("agent_message", "reasoning"):
                timeline.append(f"{kind} {json.dumps(item)}")
        elif event.get("type") == "turn.completed":
            usage = event.get("usage", {})
    return timeline, {"usage": json.dumps(usage)}, ""


# A load of an installed skill: the Skill tool for Claude, a read of its SKILL.md for either harness.
SKILL_TOOL = re.compile(r"^(?:  \[sub\] )?Skill ([\w:-]+)")
SKILL_FILE = re.compile(r"skills/([\w-]+)/SKILL\.md")


def loaded(entry: str) -> list[str]:
    match = SKILL_TOOL.match(entry)
    if match:
        return [match.group(1)]
    if re.match(r"^(?:  \[sub\] )?(?:Read|Bash|Shell) ", entry):
        return SKILL_FILE.findall(entry)
    return []


def loads(timeline: list[str]) -> list[str]:
    seen = []
    for index, entry in enumerate(timeline, 1):
        for name in loaded(entry):
            seen.append(f"{name}@{index}{' (sub)' if '[sub]' in entry else ''}")
    return seen


def tags(entry: str) -> str:
    """Marks what a shortened line can lose: the skills a read loads, a commit, a subagent that runs final-review."""
    marks = []
    if loaded(entry) and not entry.lstrip().startswith(("Skill", "[sub] Skill")):
        marks.append("loads " + ", ".join(loaded(entry)))
    shell = re.match(r"^(?:  \[sub\] )?(?:Bash|Shell) ", entry)
    if shell and re.search(r"apply_patch|cat >|tee |open\([^)]*['\"]w|write_text|sed -i", entry):
        touched = sorted(set(re.findall(r"[\w./-]+\.py\b", entry)))
        marks.append("writes " + (" ".join(touched) or "?"))
    if re.search(r"\bgit commit\b", entry) and re.match(r"^(?:  \[sub\] )?(?:Bash|Shell) ", entry):
        marks.append("commit")
    if re.match(r"^(?:Agent|Task) ", entry) and "final-review" in entry:
        marks.append("final-review subagent")
    return f"  => {'; '.join(marks)}" if marks else ""


def write_timeline(dest: Path, timeline: list[str], work: Path) -> None:
    timeline = [entry.replace(str(work), "$W") for entry in timeline]
    (dest / "timeline.txt").write_text("".join(
        f"{i:3} {short(e, 160)}{tags(e)}\n" for i, e in enumerate(timeline, 1)))


def rebuild(dest: Path) -> None:
    """Rewrites timeline.txt of a finished run from the transcript its scratch directory keeps."""
    info = dict(line.split(": ", 1) for line in (dest / "run.txt").read_text().splitlines() if ": " in line)
    work = Path(info["scratch"])
    lines = [l for l in (work / "transcript.jsonl").read_text().splitlines() if l.startswith("{")]
    timeline = (claude_timeline if info["harness"] == "claude" else codex_timeline)(lines)[0]
    write_timeline(dest, timeline, work)


def run_until_result(argv: list[str], session: Path, prompt: str, out, env: dict) -> int:
    """Runs a Claude session, copies its events to `out`, and ends its processes 5 s after the result event.

    A session the hook stopped still waits for each background command it started, and one that hangs would keep
    `claude -p` alive for as long as it runs.
    """
    with subprocess.Popen(argv, cwd=session, stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=env,
                          start_new_session=True) as process:
        process.stdin.write(prompt.encode())
        process.stdin.close()
        for line in process.stdout:
            out.write(line)
            if line.startswith(b"{") and json.loads(line)["type"] == "result":
                break
        try:
            return process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGTERM)
            return process.wait()


def main() -> None:
    if sys.argv[1:2] == ["--rebuild"]:
        for dest in sys.argv[2:]:
            rebuild(Path(dest))
        return
    parser = argparse.ArgumentParser()
    parser.add_argument("task", choices=TASKS)
    one_package = [f"{kind}-{p}" for kind in ("only", "without") for p, _ in REVIEWING]
    parser.add_argument("arm", choices=("trigger", "description", *one_package))
    parser.add_argument("harness", choices=("claude", "codex"))
    parser.add_argument("model")
    parser.add_argument("run")
    parser.add_argument("--effort", default=None)
    args = parser.parse_args()
    effort = args.effort or ("medium" if args.harness == "claude" else "high")
    task = TASKS[args.task]
    installed = task.get("installed", INSTALLED)
    if args.arm.split("-", 1)[-1] not in ("trigger", "description", *(p for p, _ in installed)):
        parser.error(f"{args.task} does not install the package of arm {args.arm}")
    if "check" in task and args.harness != "claude":
        parser.error(f"{args.task} stops through a Claude Code hook and runs on claude alone")
    model_dir = re.sub(r"^gpt-[\d.]+-", "", args.model)
    dest = task.get("results", HERE / "results") / args.task / f"{args.arm}-{args.harness}-{model_dir}-{effort}" / args.run
    if dest.exists():
        sys.exit(f"{dest} exists; pick a new run name")

    scratch = Path(os.environ.get("TRIGGER_AB_TMP", tempfile.gettempdir()))
    work = Path(tempfile.mkdtemp(prefix=f"trigger-ab-{args.task}-", dir=scratch))
    session = work / "session"
    prompt = prepare_session(task, session)
    fixture_head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=session, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL,
                                  text=True).stdout.strip()
    triggers = trigger_text(args.arm, installed)
    env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_EFFORT_LEVEL"}

    if args.harness == "claude":
        install_skills(session / ".claude/skills", installed)
        exclude(session, "/.claude/", "/CLAUDE.md")
        if args.arm != "description":
            (session / "CLAUDE.md").write_text(triggers)
        settings = {"language": "English"}
        if "check" in task:
            hook = shutil.copy(HERE / "stop_when_decided.py", work)
            command = shlex.join([sys.executable, str(hook), task["check"], fixture_head])
            settings["hooks"] = {"PostToolUse": [{"hooks": [{"type": "command", "command": command}]}]}
        argv = ["claude", "-p", "--model", args.model, "--setting-sources", "project", "--strict-mcp-config",
                "--settings", json.dumps(settings), "--no-session-persistence",
                "--permission-mode", "bypassPermissions", "--output-format", "stream-json", "--verbose",
                "--effort", effort]
    else:
        home, codex_home = work / "home", work / "codex"
        home.mkdir()
        codex_home.mkdir()
        user_auth = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "auth.json"
        (codex_home / "auth.json").symlink_to(os.path.realpath(user_auth))
        install_skills(home / ".agents/skills", installed)
        exclude(session, "/AGENTS.md")
        if args.arm != "description":
            (session / "AGENTS.md").write_text(triggers)
        env.update(HOME=str(home), CODEX_HOME=str(codex_home))
        for name in ("ZDOTDIR", "BASH_ENV", "ENV"):
            env.pop(name, None)
        argv = ["codex", "exec", "-m", args.model, "-c", f"model_reasoning_effort={json.dumps(effort)}",
                "-s", "workspace-write", "--skip-git-repo-check", "--ephemeral", "--ignore-user-config",
                "--ignore-rules", "-c", "skills.bundled.enabled=false", "-c", 'web_search="disabled"']
        for feature in CODEX_DISABLED:
            argv += ["--disable", feature]
        argv += ["-C", str(session), "-o", str(work / "answer.md"), "--json", "-"]

    started = time.time()
    with (work / "transcript.jsonl").open("wb") as out:
        if "check" in task:
            code = run_until_result(argv, session, prompt, out, env)
        else:
            code = subprocess.run(argv, cwd=session, input=prompt.encode(), stdout=out, env=env).returncode
    lines = [l for l in (work / "transcript.jsonl").read_text().splitlines() if l.startswith("{")]
    if args.harness == "claude":
        timeline, metrics, answer = claude_timeline(lines)
    else:
        timeline, metrics, answer = codex_timeline(lines)
        answer = (work / "answer.md").read_text() if (work / "answer.md").exists() else ""
        metrics["duration_s"] = round(time.time() - started)

    if "check" in task:
        decision = work / "decision"
        metrics["decision"] = decision.read_text().strip() if decision.exists() else "none"
        package = PACKAGES / task["check"]
        blob = lambda path: subprocess.run(["git", "hash-object", path], cwd=ROOT, capture_output=True, text=True,
                                           check=True).stdout.strip()
        metrics["skill_blob"] = blob(package / ".apm/skills" / task["check"] / "SKILL.md")
        bodies = {path: path.read_text().split("---", 2)[2].strip()
                  for path in (package / ".apm/instructions").glob("*.instructions.md")}
        metrics["trigger_blob"] = ", ".join(blob(path) for path, body in bodies.items() if body in triggers) or "absent"

    dest.mkdir(parents=True)
    write_timeline(dest, timeline, work)
    (dest / "answer.md").write_text(answer)
    if task.get("repository"):
        git = lambda *a: subprocess.run(["git", *a], cwd=session, stdout=subprocess.PIPE, text=True).stdout
        (dest / "commit.txt").write_text(git("log", "--format=%H%n%B%n----", f"{fixture_head}..HEAD"))
        status = git("status", "--short", "--untracked-files=all")
        (dest / "diff.patch").write_text(git("diff", fixture_head)
                                         + ("\n# uncommitted:\n" + status if status.strip() else ""))
    (dest / "run.txt").write_text(
        f"task: {args.task}\narm: {args.arm}\nharness: {args.harness}\nmodel: {args.model}\neffort: {effort}\n"
        f"exit: {code}\n" + "".join(f"{k}: {v}\n" for k, v in metrics.items())
        + f"tool_calls: {len(timeline)}\nloads: {', '.join(loads(timeline)) or 'none'}\nscratch: {work}\n")
    print((dest / "run.txt").read_text())


if __name__ == "__main__":
    main()
