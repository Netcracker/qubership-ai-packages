#!/usr/bin/env python3
"""Grade one writer run on a T3 Code task. Usage (cwd /home/t3/t3code): grade_run.py RUN_ID

Everything is computed by this script, with no model judgment:
- test files the session added or changed, and product files it changed (a violation);
- tests added: full names in the changed files after the session minus the names before it;
- lines added to test files (non-blank lines of the unified diff);
- doubles of the project's own modules in the added lines, by the rule in count_own_doubles();
- for each seeded defect and each mechanical mutant: the names of the tests that fail with it applied.
"""
import difflib, hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path

OUT = Path("/home/t3/research/2026-12-29-skill-hypotheses-fable")
STUDY = Path("/home/t3/research/2026-12-28-test-authoring-rewrite")
sys.path.insert(0, str(OUT / "scripts"))
from study_harvest import run_vitest_json  # noqa: E402
from make_run import snapshot  # noqa: E402

TEST_RE = re.compile(r"(\.(test|spec|e2e)\.(ts|tsx|js|jsx|mts|mjs|cjs)$|__tests__/|/testkit/|/fixtures/|[Tt]est[A-Z_/.-])")
RUNNABLE_RE = re.compile(r"\.(test|spec)\.(ts|tsx|js|jsx|mts|mjs|cjs)$")
IMPORT_RE = re.compile(r"import\s+(?:type\s+)?([^;]*?)\s+from\s+[\"']([^\"']+)[\"']", re.S)
OWN_SPEC = re.compile(r"^(\.{1,2}/|~/|@t3tools/|#)")


def import_map(text):
    """identifier -> module specifier, for default, namespace, and named imports."""
    m = {}
    for clause, spec in IMPORT_RE.findall(text):
        for part in re.split(r"[{},]", clause):
            part = part.strip()
            if not part:
                continue
            part = re.sub(r"^type\s+", "", part)
            name = part.split(" as ")[-1].strip().lstrip("* ").strip()
            if re.match(r"^[A-Za-z_$][\w$]*$", name):
                m[name] = spec
    return m


def count_own_doubles(added, full_text):
    """Rule: a double of the project's own module is
    (1) vi.mock/vi.doMock whose module specifier is relative, '~/', '#', or '@t3tools/...';
    (2) Layer.succeed/Layer.mock/Layer.effect/Layer.sync whose first argument is an identifier (or the root of a
        member expression) that the test file imports from such a specifier.
    A Layer for a tag imported from a package outside the repository (effect, @effect/*) is a boundary double."""
    imports = import_map(full_text)
    own_vi = sum(1 for s in re.findall(r"\bvi\.(?:mock|doMock)\s*\(\s*[\"']([^\"']+)[\"']", added) if OWN_SPEC.match(s))
    own_layer, boundary_layer, own_tags = 0, 0, []
    for tag in re.findall(r"\bLayer\.(?:succeed|mock|effect|sync)\s*\(\s*([A-Za-z_$][\w$]*)", added):
        spec = imports.get(tag)
        if spec and OWN_SPEC.match(spec):
            own_layer += 1; own_tags.append(tag)
        elif spec:
            boundary_layer += 1
    return {"own_vi_mock": own_vi, "own_layer": own_layer, "own_total": own_vi + own_layer,
            "boundary_layer": boundary_layer, "own_layer_tags": sorted(set(own_tags)),
            "vi_fn": len(re.findall(r"\bvi\.fn\s*\(", added)), "vi_spyOn": len(re.findall(r"\bvi\.spyOn\s*\(", added))}


def original_bytes(entry, rel):
    for rev in (entry["sha"], entry["parent"]):
        try:
            return subprocess.check_output(["git", "show", f"{rev}:{rel}"], stderr=subprocess.DEVNULL)
        except subprocess.CalledProcessError:
            pass
    return None


def apply_edits(repo, edits):
    backups = {}
    for e in edits:
        p = repo / e["file"]
        if not p.exists():
            return False, "missing " + e["file"], backups
        backups.setdefault(e["file"], p.read_bytes())
        txt = p.read_text(encoding="utf-8", errors="replace")
        if txt.count(e["old_str"]) != 1:
            return False, f"old_str count={txt.count(e['old_str'])}", backups
        p.write_text(txt.replace(e["old_str"], e["new_str"], 1))
    return True, "ok", backups


def main():
    rid = sys.argv[1]
    recs = [json.loads(l) for l in open(OUT / "results" / "runs.jsonl")]
    rec = [r for r in recs if r["run_id"] == rid][-1]
    run_dir = Path(rec["run_dir"]); repo = run_dir / "repo"
    doc = json.loads((STUDY / "data" / "sample_fixed.json").read_text())
    entry = {x["slot_id"]: x for x in doc["main"]}[rec["slot"]]
    raw = OUT / "results" / "raw" / rid
    raw.mkdir(parents=True, exist_ok=True)

    before = json.loads((run_dir / "_snapshot.json").read_text())
    after = snapshot(repo)
    changed = sorted(k for k in after if before.get(k) != after[k])
    removed = sorted(k for k in before if k not in after)
    test_files = [k for k in changed if TEST_RE.search(k)]
    product_changed = [k for k in changed if not TEST_RE.search(k)] + removed
    runnable = [k for k in test_files if RUNNABLE_RE.search(k)]

    added_lines, added_text, per_file = 0, "", {}
    doubles = {}
    for rel in test_files:
        new = (repo / rel).read_text(encoding="utf-8", errors="replace")
        ob = original_bytes(entry, rel) if rel in before else None
        old = ob.decode("utf-8", errors="replace") if ob is not None else ""
        if rel in before and hashlib.sha1(ob or b"").hexdigest() != before[rel]:
            old = ""  # reverted test file whose pre-session text is the parent's
            pb = subprocess.run(["git", "show", f"{entry['parent']}:{rel}"], capture_output=True).stdout
            if hashlib.sha1(pb).hexdigest() == before[rel]:
                old = pb.decode("utf-8", errors="replace")
        diff = list(difflib.unified_diff(old.splitlines(), new.splitlines(), lineterm="", n=0))
        add = [l[1:] for l in diff if l.startswith("+") and not l.startswith("+++")]
        dele = [l for l in diff if l.startswith("-") and not l.startswith("---")]
        nb = [l for l in add if l.strip()]
        per_file[rel] = {"added": len(nb), "deleted": len(dele), "new_file": rel not in before}
        added_lines += len(nb)
        d = count_own_doubles("\n".join(add), new)
        for k, v in d.items():
            doubles[k] = (doubles.get(k, []) + v) if isinstance(v, list) else doubles.get(k, 0) + v
        (raw / "files" / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(repo / rel, raw / "files" / rel)
        (raw / "files" / (rel + ".diff")).write_text("\n".join(diff))
    for f in ("summary.json",):
        if (run_dir / f).exists():
            shutil.copy2(run_dir / f, raw / f)

    # names before the session: put the pre-session text back, run, restore
    names_before = set()
    saved = {rel: (repo / rel).read_bytes() for rel in runnable}
    existing = [rel for rel in runnable if rel in before]
    if existing:
        for rel in runnable:
            if rel in before:
                ob = original_bytes(entry, rel)
                pb = subprocess.run(["git", "show", f"{entry['parent']}:{rel}"], capture_output=True).stdout
                (repo / rel).write_bytes(pb if hashlib.sha1(pb).hexdigest() == before[rel] else ob)
            else:
                (repo / rel).unlink()
        r0 = run_vitest_json(repo, existing, raw / "before.json", f"fable-before-{rid}")
        names_before = {(t["file"], t["fullName"]) for t in r0["all_tests"]}
        for rel, b in saved.items():
            (repo / rel).write_bytes(b)
    clean = run_vitest_json(repo, runnable, raw / "clean.json", f"fable-clean-{rid}") if runnable else None
    names_after = {(t["file"], t["fullName"]) for t in clean["all_tests"]} if clean else set()
    added_tests = sorted(names_after - names_before)
    lost_tests = sorted(names_before - names_after)

    defects = json.loads((STUDY / "comparison" / "main_defects" / f"{rec['slot']}_defects.json").read_text())["defects"]
    mpath = OUT / "results" / "mutants" / f"{rec['slot']}.json"
    if mpath.exists():
        defects = defects + json.loads(mpath.read_text())["defects"]
    dres = []
    for d in defects:
        ok, msg, backups = apply_edits(repo, d["edits"])
        try:
            if not ok:
                dres.append({"defect_id": d["defect_id"], "kind": d.get("kind"), "applied": False, "error": msg})
                continue
            r = run_vitest_json(repo, runnable, raw / f"def_{d['defect_id']}.json", f"fable-def-{rid}-{d['defect_id']}") \
                if runnable else {"all_passed": True, "failed_names": [], "failed_tests": 0}
            fn = r["failed_names"]
            broken = any(x.startswith(("FILE_ERROR:", "NO_JSON")) for x in fn)
            dres.append({"defect_id": d["defect_id"], "kind": d.get("kind"), "applied": True,
                         "caught": (not r["all_passed"]) and not broken, "load_error": broken,
                         "failed_tests": r["failed_tests"], "failed_names": fn})
        finally:
            for rel, b in backups.items():
                (repo / rel).write_bytes(b)

    out = {**rec, "test_files": test_files, "product_changed": product_changed, "per_file": per_file,
           "added_lines": added_lines, "tests_added": len(added_tests), "added_test_names": added_tests,
           "lost_test_names": lost_tests, "doubles": doubles,
           "clean_passed": bool(clean and clean["all_passed"]),
           "clean_failed_names": clean["failed_names"] if clean else [],
           "clean_wall_ms": clean["wall_ms"] if clean else None,
           "defects": dres,
           "caught_seeded": sum(1 for x in dres if x.get("caught") and x["defect_id"].startswith("D")),
           "caught_mech": sum(1 for x in dres if x.get("caught") and x["defect_id"].startswith("X")),
           "n_seeded": sum(1 for x in dres if x["defect_id"].startswith("D") and x.get("applied")),
           "n_mech": sum(1 for x in dres if x["defect_id"].startswith("X") and x.get("applied"))}
    (OUT / "results" / "t3").mkdir(parents=True, exist_ok=True)
    (OUT / "results" / "t3" / f"{rid}.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("run_id", "slot", "arm", "model", "tests_added", "added_lines", "doubles",
                                           "clean_passed", "caught_seeded", "n_seeded", "caught_mech", "n_mech",
                                           "product_changed", "lost_test_names")}))


if __name__ == "__main__":
    main()
