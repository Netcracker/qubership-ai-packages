#!/usr/bin/env python3
"""PostToolUse hook of run_trigger_ab.py: ends a session once a load check is decided.

Usage, as the hook command: stop_when_decided.py <skill> <fixture head>

The first of these to happen ends the session and writes one line to `decision` in the parent of the session directory:

- `loaded`: the session loaded <skill>, through the Skill tool or by reading its SKILL.md.
- `edited`: the working tree or HEAD differs from <fixture head>.
"""

import json
import re
import subprocess
import sys
from pathlib import Path


def git(session: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=session, capture_output=True, text=True, check=True).stdout.strip()


def main() -> None:
    skill, head = sys.argv[1:]
    event = json.load(sys.stdin)
    args = event["tool_input"]
    session = Path(__file__).resolve().parent / "session"
    decision = session.parent / "decision"
    read = f"{args.get('file_path', '')} {args.get('command', '')}"
    if (event["tool_name"] == "Skill" and args.get("skill") == skill) or re.search(
            rf"skills/{re.escape(skill)}/SKILL\.md", read):
        verdict = "loaded"
    elif git(session, "status", "--porcelain") or git(session, "rev-parse", "HEAD") != head:
        verdict = "edited"
    else:
        return
    if not decision.exists():
        decision.write_text(verdict + "\n")
    print(json.dumps({"continue": False, "stopReason": f"check decided: {verdict}"}))


if __name__ == "__main__":
    main()
