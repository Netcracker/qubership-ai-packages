from pathlib import Path
p = Path("/home/t3/research/2026-12-28-t3code-tests/scripts/diff_deleted_tests.py")
src = p.read_text()
old_fn_start = src.index("def parse_run_dir(")
old_fn_end = src.index("def main():")
new_fn = '''def parse_run_dir(run_dir: Path, worktree_prefix: str):
    """Read all vitest *.json (excluding manifest.json) and nonvitest__*.log files directly from run_dir."""
    manifest = json.loads((run_dir / "manifest.json").read_text()) if (run_dir / "manifest.json").exists() else {}
    tests = []
    file_stats = {}
    occ_counter = Counter()
    norm_prefix = str(Path(worktree_prefix).resolve()) + "/"

    def pkg_from_json_name(name: str):
        stem = name[:-5]  # drop .json
        if stem.startswith("apps__server"):
            return "apps/server"
        if stem.startswith("apps__web__unit"):
            return "apps/web:unit"
        if stem.startswith("apps__web__browser"):
            return "apps/web:browser"
        return stem.replace("__", "/")

    for jpath in sorted(run_dir.glob("*.json")):
        if jpath.name in ("manifest.json", "overlay_info.json", "eval_summary.json", "eval_failures.json", "eval_file_errors.json"):
            continue
        if jpath.stat().st_size == 0:
            continue
        pkg = pkg_from_json_name(jpath.name)
        d = json.loads(jpath.read_text())
        for tr in d.get("testResults", []):
            fname = tr.get("name", "")
            rel = fname[len(norm_prefix):] if fname.startswith(norm_prefix) else fname
            f_dur_ms = (tr.get("endTime", 0) or 0) - (tr.get("startTime", 0) or 0)
            a_res = tr.get("assertionResults", [])
            file_stats[rel] = {
                "package": pkg,
                "status": tr.get("status"),
                "duration_ms": f_dur_ms,
                "num_tests": len(a_res),
                "message": (tr.get("message") or "")[:1000],
            }
            for ar in a_res:
                full_name = ar.get("fullName") or " ".join(ar.get("ancestorTitles", []) + [ar.get("title", "")])
                occ_counter[(rel, full_name)] += 1
                occ = occ_counter[(rel, full_name)]
                tests.append({
                    "file": rel,
                    "fullName": full_name,
                    "occurrence": occ,
                    "title": ar.get("title", ""),
                    "ancestorTitles": ar.get("ancestorTitles", []),
                    "status": ar.get("status"),
                    "duration_ms": ar.get("duration") or 0,
                    "package": pkg,
                    "failureMessages": [m[:800] for m in (ar.get("failureMessages") or [])[:2]],
                })

    for lpath in sorted(run_dir.glob("nonvitest__*.log")):
        slug = lpath.name[len("nonvitest__"):-len(".log")]
        rel = slug.replace("__", "/")
        txt = lpath.read_text(errors="replace")
        is_py = rel.endswith(".py")
        file_stats[rel] = {
            "package": "_nonvitest",
            "status": "passed",
            "duration_ms": 0,
            "num_tests": 0,
            "message": "",
        }
        if not is_py:
            for line in txt.splitlines():
                m = re.match(r"^(ok|not ok)\\s+\\d+\\s+-\\s+(.+)$", line)
                if m:
                    st = "passed" if m.group(1) == "ok" else "failed"
                    if st == "failed":
                        file_stats[rel]["status"] = "failed"
                    name = m.group(2).strip()
                    occ_counter[(rel, name)] += 1
                    tests.append({
                        "file": rel,
                        "fullName": name,
                        "occurrence": occ_counter[(rel, name)],
                        "title": name,
                        "ancestorTitles": [],
                        "status": st,
                        "duration_ms": 0,
                        "package": "_nonvitest",
                        "failureMessages": [] if st == "passed" else [txt[-500:]],
                    })
                    file_stats[rel]["num_tests"] += 1
        else:
            for line in txt.splitlines():
                m = re.match(r"^(\\S+\\s+\\([^)]+\\))\\s+\\.\\.\\.\\s+(ok|FAIL|ERROR|skipped.*)$", line)
                if m:
                    name = m.group(1).strip()
                    st = "passed" if m.group(2) == "ok" else ("skipped" if m.group(2).startswith("skipped") else "failed")
                    if st == "failed":
                        file_stats[rel]["status"] = "failed"
                    occ_counter[(rel, name)] += 1
                    tests.append({
                        "file": rel,
                        "fullName": name,
                        "occurrence": occ_counter[(rel, name)],
                        "title": name,
                        "ancestorTitles": [],
                        "status": st,
                        "duration_ms": 0,
                        "package": "_nonvitest",
                        "failureMessages": [] if st == "passed" else [txt[-500:]],
                    })
                    file_stats[rel]["num_tests"] += 1

    return tests, file_stats, manifest

'''
p.write_text(src[:old_fn_start] + new_fn + src[old_fn_end:])
print("Updated diff_deleted_tests.py")
