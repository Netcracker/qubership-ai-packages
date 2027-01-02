#!/usr/bin/env python3
"""Rebuild results/launches.jsonl from the session transcript: one row per delegated agent.

Each row has the run id taken from the brief path in the task text, the provider instance, the model, and the
delegated-task id. The transcript path is the only input; nothing else is read from it.
"""
import json, re, sys
from pathlib import Path

OUT = Path("/home/t3/research/2026-12-29-skill-hypotheses-fable/results/launches.jsonl")
calls, results = {}, {}
for l in open(sys.argv[1]):
    try:
        d = json.loads(l)
    except ValueError:
        continue
    c = (d.get("message") or {}).get("content")
    if not isinstance(c, list):
        continue
    for b in c:
        if b.get("type") == "tool_use" and b["name"].endswith("delegate_task"):
            calls[b["id"]] = b["input"]
        elif b.get("type") == "tool_result" and b.get("tool_use_id") in calls:
            t = b.get("content")
            t = t if isinstance(t, str) else " ".join(x.get("text", "") for x in t if isinstance(x, dict))
            m = re.search(r'"taskId":"([^"]+)"', t)
            results[b["tool_use_id"]] = m.group(1) if m else None
rows = []
for k, i in calls.items():
    m = re.search(r"/(runs|seed)/([A-Za-z0-9]+)/brief\.md", i["task"])
    rows.append({"run_id": ("seed-" if m and m.group(1) == "seed" else "") + (m.group(2) if m else "?"),
                 "provider": i["target"].get("providerInstanceId"), "model": i["target"].get("model"),
                 "options": i["target"].get("options"), "task": results.get(k)})
OUT.write_text("".join(json.dumps(r) + "\n" for r in rows))
by = {}
for r in rows:
    by[r["model"]] = by.get(r["model"], 0) + 1
print(len(rows), by)
