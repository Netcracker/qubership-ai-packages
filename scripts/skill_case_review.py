"""Collect reports, metrics, and optional tool logs from review sessions."""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

from skill_case_workspace import validate_session
from skill_tree import Refusal

NETWORK = re.compile(r"\b(gh|curl|wget)\b|\bgit\b[^|;&]*\b(fetch|pull|clone|remote|ls-remote)\b")
PATH = re.compile(r"""(?<![\w./])(/[^\s'"\x60;|&)]+|~[^\s'"\x60;|&)]*|\.\.(?:/[^\s'"\x60;|&)]*)?)""")
CHDIR = re.compile(r"(?:^|[;&|(]|\bthen|\bdo)\s*(cd|pushd)\b")
ALLOW_MISSING = getattr(os.path, "ALLOW_MISSING", None)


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
            if needs_review(name, args, session, skills):
                flagged.append(call)
    (work / "out/tools.txt").write_text("".join(call + "\n" for call in calls), encoding="utf-8",
                                       errors="backslashreplace")
    (work / "out/access.txt").write_text("".join(call + "\n" for call in flagged), encoding="utf-8",
                                        errors="backslashreplace")
    if flagged:
        print(f"{len(flagged)} tool calls to check first. See access.txt.", file=sys.stderr)
    if result is None:
        raise Refusal("Claude's transcript has no result event")
    return result


def resolve_audit_path(path: Path) -> Path:
    if ALLOW_MISSING is not None:
        return Path(os.path.realpath(path, strict=ALLOW_MISSING))
    try:
        return path.resolve(strict=True)
    except FileNotFoundError:
        return path.resolve()


def needs_review(name: str, args: dict, session: Path, skills: Path) -> bool:
    paths = [args[key] for key in ("file_path", "path", "notebook_path") if isinstance(args.get(key), str)]
    command = args.get("command", "") if name == "Bash" else ""
    if name in ("WebFetch", "WebSearch") or NETWORK.search(command) or CHDIR.search(command):
        return True
    paths.extend(PATH.findall(command))
    for path in paths:
        try:
            real = resolve_audit_path(session / Path(path).expanduser())
        except (OSError, RuntimeError, ValueError):
            return True
        if not any(real.is_relative_to(root) for root in (session, skills, Path("/dev"))):
            return True
    return False
