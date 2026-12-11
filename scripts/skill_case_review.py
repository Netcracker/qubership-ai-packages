"""Collect reports, metrics, and optional tool logs from review sessions."""

from __future__ import annotations

import json
import re
import shlex
import sys
from pathlib import Path

from skill_case_workspace import validate_session
from skill_tree import Refusal

NETWORK = re.compile(r"\b(gh|curl|wget)\b|\bgit\b[^|;&]*\b(fetch|pull|clone|remote|ls-remote)\b")
PATH = re.compile(r"""(?<![\w./])(/[^\s'"\x60;|&)]+|~[^\s'"\x60;|&)]*|\.\.(?:/[^\s'"\x60;|&)]*)?)""")
CHDIR = re.compile(r"(?:^|[;&|(]|\bthen|\bdo)\s*(cd|pushd)\b")


def collect_review(work: Path, capture: bytes, name: str, *, audit_tools: bool,
                   require_multiple_turns: bool) -> None:
    out = work / "out"
    result = collect_tool_calls(work, capture) if audit_tools else json.loads(capture)
    validate_session(result, require_multiple_turns=require_multiple_turns)
    turns = result["num_turns"]
    lines = [f"cost_usd: {result['total_cost_usd']:.2f}", f"turns: {turns}",
             f"duration_s: {result['duration_ms'] // 1000}"]
    for model, usage in result["modelUsage"].items():
        lines.append(
            f"{model}: cost_usd {usage['costUSD']:.2f}, input {usage['inputTokens']}, output {usage['outputTokens']}, "
            f"cache_read {usage['cacheReadInputTokens']}, cache_write {usage['cacheCreationInputTokens']}"
        )
    (out / f"{name}.md").write_text(result["result"].rstrip("\n") + "\n", encoding="utf-8")
    (out / "run.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def collect_tool_calls(work: Path, capture: bytes) -> dict:
    session = (work / "session").resolve()
    skills = (work / "skills").resolve()
    handover = (work / "handover").resolve()
    calls, flagged = [], []
    result = None
    for line in capture.splitlines():
        event = json.loads(line)
        if event["type"] == "result":
            result = event
        if event["type"] != "assistant":
            continue
        for block in event["message"]["content"]:
            if block["type"] != "tool_use":
                continue
            name, args = block["name"], block["input"]
            text = (next((args[key] for key in ("command", "file_path", "path", "url", "query") if args.get(key)), None)
                    or json.dumps(args))
            call = f"{name}: {' '.join(str(text).split())}"
            calls.append(call)
            if needs_review(name, args, session, skills, handover):
                flagged.append(call)
    write_audit(work, calls, flagged)
    if result is None:
        raise Refusal("Claude's transcript has no result event")
    return result


def write_audit(work: Path, calls: list[str], flagged: list[str]) -> None:
    """Write every tool call to tools.txt and the flagged ones to access.txt, and say on stderr how many are flagged."""
    (work / "out/tools.txt").write_text("".join(call + "\n" for call in calls), encoding="utf-8",
                                       errors="backslashreplace")
    (work / "out/access.txt").write_text("".join(call + "\n" for call in flagged), encoding="utf-8",
                                        errors="backslashreplace")
    if flagged:
        print(f"{len(flagged)} tool calls to check first. See access.txt.", file=sys.stderr)


# The shells codex runs a command through, as `<shell> -lc '<command>'`.
CODEX_SHELLS = ("bash", "sh", "zsh")


def codex_command(command: str) -> str:
    """Return the command codex ran without the `<shell> -lc` wrapper, or as printed where it has none."""
    try:
        words = shlex.split(command)
    except ValueError:
        return command
    if len(words) == 3 and words[0].rsplit("/", 1)[-1] in CODEX_SHELLS and words[1] in ("-c", "-lc"):
        return words[2]
    return command


def collect_codex_tool_calls(work: Path, events: list[dict], skills: Path | None = None) -> None:
    """Write tools.txt and access.txt from the tool items of codex exec --json events, as collect_tool_calls does.

    codex reads files through shell commands, so a command is checked as a Bash call of a claude session is. A
    file change, web search, or MCP tool call is always flagged: a review session writes nothing and has no network.
    A subagent's commands are not among the events, so neither file lists them. skills is the directory of the
    staged skills, work/skills where not given.
    """
    session = (work / "session").resolve()
    skills = (skills or work / "skills").resolve()
    handover = (work / "handover").resolve()
    calls, flagged = [], []
    for event in events:
        if event.get("type") != "item.completed":
            continue
        item = event["item"]
        kind = item.get("type")
        if kind == "command_execution":
            command = codex_command(item["command"])
            call = f"Bash: {' '.join(command.split())}"
            flag = needs_review("Bash", {"command": command}, session, skills, handover)
        elif kind == "file_change":
            call = "file_change: " + " ".join(change.get("path", "?") for change in item.get("changes", []))
            flag = True
        elif kind in ("web_search", "mcp_tool_call"):
            call = f"{kind}: {item.get('query') or item.get('tool') or json.dumps(item)}"
            flag = True
        elif kind == "collab_tool_call":
            call = f"{kind}: {item.get('tool') or json.dumps(item)}"
            flag = False
        else:
            continue
        calls.append(call)
        if flag:
            flagged.append(call)
    write_audit(work, calls, flagged)


def needs_review(name: str, args: dict, session: Path, skills: Path, handover: Path | None = None) -> bool:
    paths = [args[key] for key in ("file_path", "path", "notebook_path") if isinstance(args.get(key), str)]
    command = args.get("command", "") if name == "Bash" else ""
    if name in ("WebFetch", "WebSearch") or NETWORK.search(command) or CHDIR.search(command):
        return True
    paths.extend(PATH.findall(command))
    for path in paths:
        try:
            real = (session / Path(path).expanduser()).resolve()
        except (OSError, RuntimeError, ValueError):
            return True
        roots = (session, skills, Path("/dev")) + ((handover,) if handover else ())
        if not any(real.is_relative_to(root) for root in roots):
            return True
    return False
