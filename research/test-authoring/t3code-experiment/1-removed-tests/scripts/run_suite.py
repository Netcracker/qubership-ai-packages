#!/usr/bin/env python3
"""Isolated Vitest + non-Vitest suite runner using safere's machine-run exclusive lock
PER PACKAGE / SHARD so we alternate cleanly with benchmarks.
Timeout runs INSIDE the locked command so lock-wait time never counts against timeouts.
Uses up to 8 workers when >=16 GB RAM is available under the lock, else 4; retries rc=75; falls back to 2 on OOM."""
import argparse
import json
import os
import re
import subprocess
import time
from pathlib import Path

os.makedirs("/home/t3/tmp/t3code-tests-research", exist_ok=True)
os.environ["TMPDIR"] = "/home/t3/tmp/t3code-tests-research"

RES = Path("/home/t3/research/2026-12-28-t3code-tests")
ISO_WRAPPER = str(RES / "scripts" / "run_isolated.sh")
MACHINE_RUN = str(RES / "scripts" / "machine-run")

def avail_mb():
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) // 1024
    except Exception:
        pass
    return 12000

def discover_packages(worktree: Path):
    pkgs = []
    for p in sorted(worktree.glob("**/package.json")):
        rel = p.relative_to(worktree)
        parts = rel.parts
        if "node_modules" in parts or ".repos" in parts or len(parts) == 1:
            continue
        try:
            d = json.loads(p.read_text())
        except Exception:
            continue
        t = d.get("scripts", {}).get("test")
        if not t:
            vc = p.parent / "vite.config.ts"
            if vc.exists():
                m = re.search(r'test:\s*\{[^}]*?command:\s*["\']([^"\']+)["\']', vc.read_text(), re.S)
                if m:
                    t = m.group(1)
            if not t and str(rel.parent) == "apps/desktop":
                t = "vp test run --passWithNoTests"
        if t:
            pkgs.append({
                "dir": str(rel.parent),
                "name": d.get("name", str(rel.parent)),
                "test_cmd": t,
            })
    return pkgs

def run_locked_cmd(cmd, cwd, out_json: Path, log_file: Path, label: str, req_workers: int, timeout_s: int):
    workers = min(req_workers, 8)
    oom_retries = 0
    lowmem_waits = 0
    while True:
        adj_cmd = [
            (f"--maxWorkers={workers}" if arg.startswith("--maxWorkers=") else arg)
            for arg in cmd
        ]
        env = os.environ.copy()
        env["VITEST_MAX_WORKERS"] = str(workers)
        env["TMPDIR"] = "/home/t3/tmp/t3code-tests-research"
        full_cmd = [
            "python3", MACHINE_RUN,
            "--label", f"t3code-research-{label}",
            "--",
            "timeout", "-k", "15", str(timeout_s),
            ISO_WRAPPER,
        ] + adj_cmd
        t0 = time.monotonic()
        with open(log_file, "wb") as lf:
            proc = subprocess.run(
                full_cmd,
                cwd=str(cwd),
                env=env,
                stdout=lf,
                stderr=subprocess.STDOUT,
            )
            rc = proc.returncode
        wall_s = time.monotonic() - t0
        timed_out = (rc == 124)

        if rc == 75 and lowmem_waits < 15:
            lowmem_waits += 1
            print(f"  [LOW-MEM rc=75] waiting 30s before retry {lowmem_waits}/15...", flush=True)
            time.sleep(30)
            continue
        if rc == 137 and workers > 2 and oom_retries < 2:
            oom_retries += 1
            workers = 2
            print(f"  [OOM rc=137] retrying {label} with max_workers=2...", flush=True)
            continue
        return {
            "cmd": adj_cmd,
            "cwd": str(cwd),
            "rc": rc,
            "timed_out": timed_out,
            "workers_used": workers,
            "wall_s": round(wall_s, 3),
            "json_exists": out_json.exists() and out_json.stat().st_size > 0,
            "json_path": str(out_json),
            "log_path": str(log_file),
        }

def run_server_waves(worktree: Path, out_dir: Path, label_prefix: str, file_list=None, timeout_s=720):
    """Run apps/server as 8 shards in 2 locked waves of 4 parallel shards each (~90s per wave)
    so we alternate cleanly with safere while staying <=4 workers per wave."""
    pkg_dir = worktree / "apps/server"
    for old in out_dir.glob("apps__server__shard*.json"):
        old.unlink()
    total_shards = 8
    wave_size = 4
    t0 = time.monotonic()
    shard_results = []

    for wave_idx in range(0, total_shards, wave_size):
        wave_shards = list(range(wave_idx + 1, min(total_shards, wave_idx + wave_size) + 1))
        # Build a small bash driver for this 4-shard wave inside ONE machine-run lock
        subcmds = []
        active_shards = []
        for idx in wave_shards:
            out_json = out_dir / f"apps__server__shard{idx}.json"
            log_file = out_dir / f"apps__server__shard{idx}.log"
            if file_list is not None:
                sf = [f for i, f in enumerate(file_list) if i % total_shards == (idx - 1)]
                if not sf:
                    shard_results.append({"shard": idx, "skipped": True, "rc": 0, "json_exists": False, "wall_s": 0.0})
                    continue
                files_arg_file = out_dir / f"apps__server__shard{idx}.files"
                files_arg_file.write_text("\n".join(sf) + "\n")
                # Read file list cleanly in bash via mapfile
                cmd_str = (
                    f'(mapfile -t SF < "{files_arg_file}"; '
                    f'VITEST_MAX_WORKERS=1 "{ISO_WRAPPER}" vp test run --no-file-parallelism --maxWorkers=1 --testTimeout=15000 --hookTimeout=15000 '
                    f'--reporter=json --outputFile="{out_json}" --passWithNoTests "${{SF[@]}}" > "{log_file}" 2>&1)'
                )
            else:
                cmd_str = (
                    f'(VITEST_MAX_WORKERS=1 "{ISO_WRAPPER}" vp test run --no-file-parallelism --maxWorkers=1 --testTimeout=15000 --hookTimeout=15000 '
                    f'--shard {idx}/{total_shards} --reporter=json --outputFile="{out_json}" --passWithNoTests > "{log_file}" 2>&1)'
                )
            subcmds.append(cmd_str)
            active_shards.append((idx, out_json, log_file))

        if not active_shards:
            continue

        wave_script = out_dir / f"apps__server__wave{wave_idx//wave_size + 1}.sh"
        lines = [
            "#!/usr/bin/env bash",
            "set -u",
            'export TMPDIR="/home/t3/tmp/t3code-tests-research"',
            "pids=()",
        ]
        for c in subcmds:
            lines.append(f"{c} &")
            lines.append("pids+=($!)")
        lines.append("rc=0")
        lines.append('for p in "${pids[@]}"; do wait "$p" || rc=$?; done')
        lines.append("exit 0")  # individual shard JSONs carry pass/fail
        wave_script.write_text("\n".join(lines) + "\n")
        wave_script.chmod(0o755)

        wave_log = out_dir / f"apps__server__wave{wave_idx//wave_size + 1}.log"
        wt0 = time.monotonic()
        with open(wave_log, "wb") as lf:
            proc = subprocess.run(
                [
                    "python3", MACHINE_RUN,
                    "--label", f"t3code-research-{label_prefix}-server-w{wave_idx//wave_size + 1}",
                    "--",
                    "timeout", "-k", "15", str(timeout_s),
                    "bash", str(wave_script),
                ],
                cwd=str(pkg_dir),
                stdout=lf,
                stderr=subprocess.STDOUT,
            )
        w_wall = round(time.monotonic() - wt0, 3)
        for idx, out_json, log_file in active_shards:
            shard_results.append({
                "shard": idx,
                "rc": proc.returncode,
                "wall_s": w_wall,
                "json_exists": out_json.exists() and out_json.stat().st_size > 0,
                "json_path": str(out_json),
                "log_path": str(log_file),
            })

    shard_results.sort(key=lambda r: r["shard"])
    return {
        "package": "apps/server",
        "shards_count": total_shards,
        "wall_s": round(time.monotonic() - t0, 3),
        "shards": shard_results,
    }

def run_web(worktree: Path, out_dir: Path, label_prefix: str, unit_files=None, browser_files=None, timeout_s=600):
    pkg_dir = worktree / "apps/web"
    out = {"package": "apps/web", "projects": {}}
    t0 = time.monotonic()
    req_w = 8 if avail_mb() >= 16384 else 4

    if unit_files is None or len(unit_files) > 0:
        ushards = []
        n_ushards = 4 if (unit_files is None or len(unit_files) > 80) else 1
        for idx in range(1, n_ushards + 1):
            out_json = out_dir / f"apps__web__unit__shard{idx}.json"
            log_file = out_dir / f"apps__web__unit__shard{idx}.log"
            cmd = [
                "vp", "test", "run",
                "--passWithNoTests",
                "--project", "unit",
                "--testTimeout=15000",
                "--hookTimeout=15000",
                f"--maxWorkers={req_w}",
                "--reporter=json",
                f"--outputFile={out_json}",
            ]
            if unit_files is not None:
                sf = [f for i, f in enumerate(unit_files) if i % n_ushards == (idx - 1)]
                if not sf:
                    continue
                cmd.extend(sf)
            elif n_ushards > 1:
                cmd.extend(["--shard", f"{idx}/{n_ushards}"])
            r = run_locked_cmd(cmd, pkg_dir, out_json, log_file, f"{label_prefix}-web-u{idx}", req_w, 240)
            r["shard"] = idx
            ushards.append(r)
        out["projects"]["unit"] = ushards

    if browser_files is None or len(browser_files) > 0:
        bshards = []
        n_bshards = 4 if (browser_files is None or len(browser_files) > 150) else 1
        for idx in range(1, n_bshards + 1):
            out_json = out_dir / f"apps__web__browser__shard{idx}.json"
            log_file = out_dir / f"apps__web__browser__shard{idx}.log"
            req_bw = 6 if avail_mb() >= 16384 else 4
            cmd = [
                "vp", "test", "run",
                "--passWithNoTests",
                "--project", "browser",
                f"--maxWorkers={req_bw}",
                "--reporter=json",
                f"--outputFile={out_json}",
            ]
            if browser_files is not None:
                sf = [f for i, f in enumerate(browser_files) if i % n_bshards == (idx - 1)]
                if not sf:
                    continue
                cmd.extend(sf)
            elif n_bshards > 1:
                cmd.extend(["--shard", f"{idx}/{n_bshards}"])
            r = run_locked_cmd(cmd, pkg_dir, out_json, log_file, f"{label_prefix}-web-b{idx}", req_bw, timeout_s)
            r["shard"] = idx
            bshards.append(r)
        out["projects"]["browser"] = bshards

    out["wall_s"] = round(time.monotonic() - t0, 3)
    return out

def run_node_and_py_tests(worktree: Path, out_dir: Path, label_prefix: str, target_files=None):
    results = []
    if target_files is None:
        node_files = sorted(
            [str(p.relative_to(worktree)) for p in worktree.glob(".github/scripts/*.test.*js")] +
            [str(p.relative_to(worktree)) for p in worktree.glob("apps/desktop/scripts/*.test.mjs")] +
            [str(p.relative_to(worktree)) for p in worktree.glob("apps/mobile/plugins/*.test.mjs")]
        )
        py_files = sorted(
            [str(p.relative_to(worktree)) for p in worktree.glob(".github/scripts/*.test.py")] +
            [str(p.relative_to(worktree)) for p in worktree.glob("scripts/*.test.py")]
        )
    else:
        node_files = [f for f in target_files if f.endswith((".test.cjs", ".test.mjs"))]
        py_files = [f for f in target_files if f.endswith(".test.py")]

    for f in node_files:
        p = worktree / f
        if not p.exists():
            continue
        slug = f.replace("/", "__")
        log_file = out_dir / f"nonvitest__{slug}.log"
        out_json = out_dir / f"nonvitest__{slug}.tap"
        res = run_locked_cmd(["node", "--test", "--test-reporter=tap", f], worktree, out_json, log_file, f"{label_prefix}-nv", 1, 120)
        res["file"] = f
        res["kind"] = "node_test"
        results.append(res)

    for f in py_files:
        p = worktree / f
        if not p.exists():
            continue
        slug = f.replace("/", "__")
        log_file = out_dir / f"nonvitest__{slug}.log"
        out_json = out_dir / f"nonvitest__{slug}.txt"
        res = run_locked_cmd(["python3", "-B", "-m", "unittest", "-v", f], worktree, out_json, log_file, f"{label_prefix}-nv", 1, 120)
        res["file"] = f
        res["kind"] = "python_test"
        results.append(res)

    return results

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--worktree", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--only-packages", nargs="*")
    ap.add_argument("--files-json")
    ap.add_argument("--skip-existing", action="store_true")
    args = ap.parse_args()

    worktree = Path(args.worktree).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    label_prefix = out_dir.name.replace("ckpt_", "")

    files_map = json.loads(Path(args.files_json).read_text()) if args.files_json else None
    pkgs = discover_packages(worktree)
    if args.only_packages:
        only = set(args.only_packages)
        pkgs = [p for p in pkgs if p["dir"] in only]

    manifest_path = out_dir / "manifest.json"
    if manifest_path.exists() and (args.skip_existing or args.only_packages):
        summary = json.loads(manifest_path.read_text())
    else:
        summary = {
            "worktree": str(worktree),
            "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "locked_per_package": True,
            "packages": {},
            "nonvitest": [],
        }

    BIG_PKGS = {"apps/desktop", "apps/mobile", "apps/server", "apps/web", "packages/client-runtime"}
    big_pkgs = [p for p in pkgs if p["dir"] in BIG_PKGS]
    small_pkgs = [p for p in pkgs if p["dir"] not in BIG_PKGS]

    for pkg in big_pkgs:
        pdir = pkg["dir"]
        if files_map is not None and pdir not in files_map:
            continue
        if args.skip_existing and pdir in summary["packages"]:
            print(f"[SKIP] {pdir}", flush=True)
            continue

        print(f"[RUN] {pdir} ...", flush=True)
        if pdir == "apps/server":
            fl = files_map[pdir] if files_map is not None else None
            res = run_server_waves(worktree, out_dir, label_prefix, file_list=fl)
        elif pdir == "apps/web":
            if files_map is not None:
                fl = files_map[pdir]
                u_fl = [f for f in fl if ".browser.test." not in f]
                b_fl = [f for f in fl if ".browser.test." in f]
            else:
                u_fl = None
                b_fl = None
            res = run_web(worktree, out_dir, label_prefix, unit_files=u_fl, browser_files=b_fl)
        else:
            slug = pdir.replace("/", "__")
            out_json = out_dir / f"{slug}.json"
            log_file = out_dir / f"{slug}.log"
            fl = files_map[pdir] if files_map is not None else None
            fl_resolved = None
            if fl is not None:
                fl_resolved = [os.path.relpath(worktree / f, worktree / pdir) if f.startswith("native/") else f for f in fl]
            extra = ([] if "--passWithNoTests" in pkg["test_cmd"] else ["--passWithNoTests"]) + (fl_resolved if fl_resolved is not None else [])
            req_w = 8 if avail_mb() >= 16384 else 4
            cmd = pkg["test_cmd"].split() + ["--testTimeout=15000", "--hookTimeout=15000", f"--maxWorkers={req_w}", "--reporter=json", f"--outputFile={out_json}"] + extra
            res = run_locked_cmd(cmd, worktree / pdir, out_json, log_file, f"{label_prefix}-{slug}", req_w, 420)
            res["package"] = pdir

        summary["packages"][pdir] = res
        manifest_path.write_text(json.dumps(summary, indent=2))
        print(f"[DONE] {pdir} wall={res.get('wall_s')}s", flush=True)

    # Run small packages in batches of 12 inside ONE ~45s machine-run lock so we don't pay 35 lock waits for 1s packages!
    pending_small = [
        p for p in small_pkgs
        if (files_map is None or p["dir"] in files_map)
        and not (args.skip_existing and p["dir"] in summary["packages"])
    ]
    for b_idx in range(0, len(pending_small), 12):
        batch = pending_small[b_idx:b_idx + 12]
        req_w = 8 if avail_mb() >= 16384 else 4
        b_script = out_dir / f"small_batch_{b_idx//12 + 1}.sh"
        b_log = out_dir / f"small_batch_{b_idx//12 + 1}.log"
        lines = ["#!/usr/bin/env bash", "set -u", 'export TMPDIR="/home/t3/tmp/t3code-tests-research"']
        meta = []
        for pkg in batch:
            pdir = pkg["dir"]
            slug = pdir.replace("/", "__")
            out_json = out_dir / f"{slug}.json"
            log_file = out_dir / f"{slug}.log"
            fl = files_map[pdir] if files_map is not None else None
            fl_resolved = [os.path.relpath(worktree / f, worktree / pdir) if f.startswith("native/") else f for f in fl] if fl is not None else []
            extra = ([] if "--passWithNoTests" in pkg["test_cmd"] else ["--passWithNoTests"]) + fl_resolved
            cmd_parts = pkg["test_cmd"].split() + ["--testTimeout=15000", "--hookTimeout=15000", f"--maxWorkers={req_w}", "--reporter=json", f"--outputFile={out_json}"] + extra
            import shlex
            cmd_q = " ".join(shlex.quote(c) for c in cmd_parts)
            lines.append(f'echo "[BATCH-RUN] {pdir}"')
            lines.append(f'(cd {shlex.quote(str(worktree / pdir))} && timeout -k 10 90 env VITEST_MAX_WORKERS={req_w} {shlex.quote(ISO_WRAPPER)} {cmd_q} > {shlex.quote(str(log_file))} 2>&1) || true')
            meta.append((pdir, out_json, log_file))
        lines.append("exit 0")
        b_script.write_text("\n".join(lines) + "\n")
        b_script.chmod(0o755)
        print(f"[RUN] small batch {b_idx//12 + 1} ({len(batch)} pkgs) ...", flush=True)
        bt0 = time.monotonic()
        with open(b_log, "wb") as lf:
            proc = subprocess.run([
                "python3", MACHINE_RUN,
                "--label", f"t3code-research-{label_prefix}-small-b{b_idx//12 + 1}",
                "--", "timeout", "-k", "15", "420",
                "bash", str(b_script),
            ], cwd=str(worktree), stdout=lf, stderr=subprocess.STDOUT)
        bwall = round(time.monotonic() - bt0, 3)
        for pdir, out_json, log_file in meta:
            summary["packages"][pdir] = {
                "package": pdir,
                "rc": proc.returncode,
                "wall_s": bwall,
                "json_exists": out_json.exists() and out_json.stat().st_size > 0,
                "json_path": str(out_json),
                "log_path": str(log_file),
            }
        manifest_path.write_text(json.dumps(summary, indent=2))
        print(f"[DONE] small batch {b_idx//12 + 1} wall={bwall}s", flush=True)

    if not args.only_packages:
        nv_files = files_map.get("_nonvitest") if files_map is not None else None
        if files_map is None or nv_files:
            print("[RUN] non-vitest tests ...", flush=True)
            summary["nonvitest"] = run_node_and_py_tests(worktree, out_dir, label_prefix, target_files=nv_files)
            manifest_path.write_text(json.dumps(summary, indent=2))
            print(f"[DONE] non-vitest ({len(summary['nonvitest'])} files)", flush=True)

    summary["finished_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    manifest_path.write_text(json.dumps(summary, indent=2))
    print("ALL DONE!", flush=True)

if __name__ == "__main__":
    main()
