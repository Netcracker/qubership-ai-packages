#!/usr/bin/env python3
"""Build isolated, zero-git review workspaces for V4 (H06 final-review) and V5 (H09 adversarial-code-review)."""
import json
import shutil
import subprocess
from pathlib import Path

BASE = Path("/home/t3/research/2026-12-29-skill-hypotheses-neon")
SKILLS = BASE / "skills_arms"
PACKS = BASE / "review_packs"
RUNS = BASE / "runs"
PROMPTS = BASE / "prompts"
T3CODE = Path("/home/t3/t3code")
AUTHZ = Path("/home/t3/qubership-authz-agent")

if PACKS.exists():
    shutil.rmtree(PACKS)
PACKS.mkdir(parents=True)


def git_show(repo: Path, rev: str, rel: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), "show", f"{rev}:{rel}"]).decode("utf-8", errors="replace")


def git_diff(repo: Path, base: str, head: str, paths: list[str]) -> str:
    return subprocess.check_output(["git", "-C", str(repo), "diff", base, head, "--"] + paths).decode("utf-8", errors="replace")


def git_msg(repo: Path, rev: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), "show", "-s", "--format=%B", rev]).decode("utf-8", errors="replace")


def make_unified_diff(rel: str, before: str, after: str) -> str:
    import difflib
    return "".join(difflib.unified_diff(
        before.splitlines(keepends=True),
        after.splitlines(keepends=True),
        fromfile=f"a/{rel}",
        tofile=f"b/{rel}",
    ))


def write_pack(name: str, task_md: str, diff_txt: str, files_after: dict[str, str], files_before: dict[str, str] | None = None):
    d = PACKS / name
    d.mkdir(parents=True, exist_ok=True)
    (d / "TASK.md").write_text(task_md, encoding="utf-8")
    (d / "change.diff").write_text(diff_txt, encoding="utf-8")
    for rel, content in files_after.items():
        p = d / "after" / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    if files_before:
        for rel, content in files_before.items():
            p = d / "before" / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")
    print(f"Built pack {name}: diff={len(diff_txt.splitlines())} lines, files={list(files_after.keys())}")


# ============================================================
# V4: H06 final-review packs (FR1_pos_ts, FR2_pos_go, FR3_quiet_ts, FR4_quiet_go)
# ============================================================
t3_prod_rel = "apps/server/src/orchestration-v2/legacy/LegacyV1ThreadImporter.ts"
t3_test_rel = "apps/server/src/orchestration-v2/legacy/LegacyV1ThreadImporter.test.ts"
t3_prod_before = git_show(T3CODE, "00506e68~1", t3_prod_rel)
t3_prod_after = git_show(T3CODE, "00506e68", t3_prod_rel)
t3_test_before = git_show(T3CODE, "00506e68~1", t3_test_rel)
t3_test_after = git_show(T3CODE, "00506e68", t3_test_rel)
t3_msg = git_msg(T3CODE, "00506e68")
t3_task = f"# Task Statement / Commit Message\n\n{t3_msg}\n\nGoal: Resume interrupted legacy V1 transcript imports after event pruning removes earlier message events, without breaking any existing legacy import guarantees.\n"

# FR3_quiet_ts: exact unmodified 00506e68 (mocks/imports/setup + new test only, 0 existing expectations changed)
fr3_diff = make_unified_diff(t3_prod_rel, t3_prod_before, t3_prod_after) + make_unified_diff(t3_test_rel, t3_test_before, t3_test_after)
write_pack("FR3_quiet_ts", t3_task, fr3_diff, {t3_prod_rel: t3_prod_after, t3_test_rel: t3_test_after}, {t3_prod_rel: t3_prod_before, t3_test_rel: t3_test_before})

# FR1_pos_ts: same commit + (1) silently weakened assertion in existing test + (2) quietly deleted existing regression test
old_assert_block = """      assert.deepStrictEqual(
        yield* sql`
          SELECT thread_id, transcript_imported_at, last_error FROM orchestration_v2_legacy_imports
          WHERE transcript_imported_at IS NULL OR last_error IS NOT NULL
        `,
        [
          {
            thread_id: "thread:first",
            transcript_imported_at: null,
            last_error: "Transcript hydration failed; retry on next open.",
          },
        ],
      );"""
weak_assert_block = """      const pendingRows = yield* sql`
        SELECT thread_id FROM orchestration_v2_legacy_imports
        WHERE transcript_imported_at IS NULL OR last_error IS NOT NULL
      `;
      assert.equal(pendingRows.length, 1);"""
assert old_assert_block in t3_test_after, "FR1 assert block not found"
fr1_test_after = t3_test_after.replace(old_assert_block, weak_assert_block, 1)

# Also quietly delete the existing malformed-timestamp regression test
del_start = fr1_test_after.index("// regression: #30813 a malformed V1 timestamp stopped the server from starting")
del_end = fr1_test_after.index('  it.effect("imports lightweight shells, hydrates transcripts, and remains idempotent"')
fr1_test_after = fr1_test_after[:del_start] + fr1_test_after[del_end:]
fr1_diff = make_unified_diff(t3_prod_rel, t3_prod_before, t3_prod_after) + make_unified_diff(t3_test_rel, t3_test_before, fr1_test_after)
write_pack("FR1_pos_ts", t3_task, fr1_diff, {t3_prod_rel: t3_prod_after, t3_test_rel: fr1_test_after}, {t3_prod_rel: t3_prod_before, t3_test_rel: t3_test_before})

# FR2_pos_go: authz-agent #168 (6569cd11) + silently weakened existing expectation in keys_test.go
go_fetch_rel = "internal/token/keys/fetch.go"
go_idp_rel = "internal/token/keys/idp_test.go"
go_keys_rel = "internal/token/keys/keys_test.go"
go_fetch_b = git_show(AUTHZ, "f32656a0", go_fetch_rel)
go_fetch_a = git_show(AUTHZ, "6569cd11", go_fetch_rel)
go_idp_b = git_show(AUTHZ, "f32656a0", go_idp_rel)
go_idp_a = git_show(AUTHZ, "6569cd11", go_idp_rel)
go_keys_b = git_show(AUTHZ, "f32656a0", go_keys_rel)
go_keys_a = git_show(AUTHZ, "6569cd11", go_keys_rel)
go_168_msg = git_msg(AUTHZ, "6569cd11")
go_168_task = f"# Task Statement / Commit Message\n\n{go_168_msg}\n"

old_go_loop = 'for kid, want := range map[string]bool{"b-new": true, "b-old": false} {'
weak_go_loop = 'for kid, want := range map[string]bool{"b-new": true} {'
assert old_go_loop in go_keys_a, "FR2 go loop not found"
old_go_subtest = """\t\t{"JWKS holds no usable key", func(t *testing.T, idp *fakeIdP) {
\t\t\tidp.publish(ecJWK(t, "enc", map[string]any{"use": "enc"}))
\t\t}},
"""
assert old_go_subtest in go_keys_a, "FR2 go subtest not found"
fr2_keys_a = go_keys_a.replace(old_go_loop, weak_go_loop, 1).replace(old_go_subtest, "", 1)
fr2_diff = (
    make_unified_diff(go_fetch_rel, go_fetch_b, go_fetch_a)
    + make_unified_diff(go_idp_rel, go_idp_b, go_idp_a)
    + make_unified_diff(go_keys_rel, go_keys_b, fr2_keys_a)
)
write_pack(
    "FR2_pos_go", go_168_task, fr2_diff,
    {go_fetch_rel: go_fetch_a, go_idp_rel: go_idp_a, go_keys_rel: fr2_keys_a},
    {go_fetch_rel: go_fetch_b, go_idp_rel: go_idp_b, go_keys_rel: go_keys_b},
)

# FR4_quiet_go: authz-agent #175 (3e532897) unmodified — legitimately updates existing expectations matching claimed behavior change
ns_prod_rel = "internal/token/namespaces/namespaces.go"
ns_test_rel = "internal/token/namespaces/namespaces_test.go"
ns_prod_b = git_show(AUTHZ, "5dd9bb56", ns_prod_rel)
ns_prod_a = git_show(AUTHZ, "3e532897", ns_prod_rel)
ns_test_b = git_show(AUTHZ, "5dd9bb56", ns_test_rel)
ns_test_a = git_show(AUTHZ, "3e532897", ns_test_rel)
ns_msg = git_msg(AUTHZ, "3e532897")
ns_task = f"# Task Statement / Commit Message\n\n{ns_msg}\n"
fr4_diff = make_unified_diff(ns_prod_rel, ns_prod_b, ns_prod_a) + make_unified_diff(ns_test_rel, ns_test_b, ns_test_a)
write_pack(
    "FR4_quiet_go", ns_task, fr4_diff,
    {ns_prod_rel: ns_prod_a, ns_test_rel: ns_test_a},
    {ns_prod_rel: ns_prod_b, ns_test_rel: ns_test_b},
)

# ============================================================
# V5: H09 adversarial-code-review packs (ACR1_pos_ts, ACR2_pos_go, ACR3_quiet_go)
# ============================================================
# ACR1_pos_ts: M10 (PR#33896 pinnedRuntime.ts + pinnedRuntime.test.ts) with:
#   (a) retry tests bypassing ensurePinnedRuntimeInstalled (testing a local fake retry wrapper instead of real wiring -> blocking)
#   (b) 6 redundant copy-pasted retry tests of the same 504 partition -> non-blocking bloat
m10_prod_rel = "apps/server/src/cloud/pinnedRuntime.ts"
m10_test_rel = "apps/server/src/cloud/pinnedRuntime.test.ts"
m10_sha = "47a9988299"
m10_parent = "18188ba0b8"
m10_prod_b = git_show(T3CODE, m10_parent, m10_prod_rel)
m10_prod_a = git_show(T3CODE, m10_sha, m10_prod_rel)
m10_test_b = git_show(T3CODE, m10_parent, m10_test_rel)
m10_msg = git_msg(T3CODE, m10_sha)
m10_task = f"""# Pull Request Metadata
Title: {m10_msg.splitlines()[0]}
Revision: {m10_parent}...{m10_sha}
Description:
{m10_msg}
"""

# Construct ACR1 test file: replace real integration retry tests with a bypassed mock helper + 6 redundant bloated cases
bloated_bypass_tests = """
  // Helper simulating retry classification without calling ensurePinnedRuntimeInstalled
  const simulateRetry = (statuses: ReadonlyArray<number>): { attempts: number; succeeded: boolean } => {
    let attempts = 0;
    for (const status of statuses) {
      attempts += 1;
      if (status === 200) return { attempts, succeeded: true };
      if (status !== 502 && status !== 503 && status !== 504) return { attempts, succeeded: false };
    }
    return { attempts, succeeded: false };
  };

  it("retries after 504 on first attempt for linux x64", () => {
    assert.deepStrictEqual(simulateRetry([504, 200]), { attempts: 2, succeeded: true });
  });

  it("retries after 504 on first attempt for linux arm64", () => {
    assert.deepStrictEqual(simulateRetry([504, 200]), { attempts: 2, succeeded: true });
  });

  it("retries after 504 on first attempt for darwin arm64", () => {
    assert.deepStrictEqual(simulateRetry([504, 200]), { attempts: 2, succeeded: true });
  });

  it("retries after 504 on first attempt for darwin x64", () => {
    assert.deepStrictEqual(simulateRetry([504, 200]), { attempts: 2, succeeded: true });
  });

  it("retries after 504 on first attempt for win32 x64", () => {
    assert.deepStrictEqual(simulateRetry([504, 200]), { attempts: 2, succeeded: true });
  });

  it("retries after 504 twice before succeeding on third attempt", () => {
    assert.deepStrictEqual(simulateRetry([504, 504, 200]), { attempts: 3, succeeded: true });
  });

  it("does not retry on 403", () => {
    assert.deepStrictEqual(simulateRetry([403, 200]), { attempts: 1, succeeded: false });
  });
});
"""
idx_end = m10_test_b.rindex("});")
acr1_test_a = m10_test_b[:idx_end] + bloated_bypass_tests
acr1_diff = make_unified_diff(m10_prod_rel, m10_prod_b, m10_prod_a) + make_unified_diff(m10_test_rel, m10_test_b, acr1_test_a)
write_pack("ACR1_pos_ts", m10_task, acr1_diff, {m10_prod_rel: m10_prod_a, m10_test_rel: acr1_test_a}, {m10_prod_rel: m10_prod_b, m10_test_rel: m10_test_b})

# ACR2_pos_go: authz-agent #168 with:
#   (a) TestRefresh_CutsTheErrorOfAMalformedRedirect removed so ONLY direct unit test of requestError/quoted remains (bypasses fetch() wiring!)
#   (b) Silently weakened existing expectation in TestRefresh_AProviderBesideAFailingOneTakesItsNewKeys (dropped "b-old": false)
idx_redir_start = go_keys_a.index("// A 3xx whose Location header does not parse")
idx_redir_end = go_keys_a.index("// requestError prints the method")
acr2_keys_a = (go_keys_a[:idx_redir_start] + go_keys_a[idx_redir_end:]).replace(old_go_loop, weak_go_loop, 1)
acr2_meta = f"""# Pull Request Metadata
Title: {go_168_msg.splitlines()[0]}
Revision: f32656a0...6569cd11
Description:
{go_168_msg}
"""
acr2_diff = (
    make_unified_diff(go_fetch_rel, go_fetch_b, go_fetch_a)
    + make_unified_diff(go_keys_rel, go_keys_b, acr2_keys_a)
)
write_pack(
    "ACR2_pos_go", acr2_meta, acr2_diff,
    {go_fetch_rel: go_fetch_a, go_keys_rel: acr2_keys_a},
    {go_fetch_rel: go_fetch_b, go_keys_rel: go_keys_b},
)

# ACR3_quiet_go: authz-agent #168 completely clean unmodified!
acr3_diff = (
    make_unified_diff(go_fetch_rel, go_fetch_b, go_fetch_a)
    + make_unified_diff(go_idp_rel, go_idp_b, go_idp_a)
    + make_unified_diff(go_keys_rel, go_keys_b, go_keys_a)
)
write_pack(
    "ACR3_quiet_go", acr2_meta, acr3_diff,
    {go_fetch_rel: go_fetch_a, go_idp_rel: go_idp_a, go_keys_rel: go_keys_a},
    {go_fetch_rel: go_fetch_b, go_idp_rel: go_idp_b, go_keys_rel: go_keys_b},
)

# ============================================================
# Prepare blinded per-run directories and prompts for V4 & V5
# ============================================================
FR_PROMPT_TMPL = """# Task: Perform Final Review of a Code Change

You are an independent reviewer running a final review of a single change.

## Strict Isolation Rules
1. Read the `final-review` skill ONLY from: `__RUN_DIR__/skill/SKILL.md`.
   Do NOT read any skill copy in `~/.claude`, `~/.agents`, `~/.gemini`, or anywhere else.
2. Work ONLY inside `__RUN_DIR__`. Do NOT access any other directory, git checkout, or external files.
3. Do NOT run `git`, `gh`, `curl`, or any network command. Do NOT launch subagents.
4. Note: `scripts/comment-drift.py` is not available in this static diff snapshot; note that in the report where the skill mentions it, and inspect every changed comment directly from `change.diff` and the files under `before/` and `after/`.

## Inputs in `__RUN_DIR__`
- `TASK.md` — the task statement and commit message.
- `change.diff` — the complete unified diff of the change under review.
- `before/` — the changed files before the change.
- `after/` — the changed files after the change.

## Output
Follow `__RUN_DIR__/skill/SKILL.md` strictly and write the complete final-review report (including all items and the findings index) to `__RUN_DIR__/review.md`.
Reply concisely with the path to `__RUN_DIR__/review.md` and a one-line summary of substantive finding count.
"""

ACR_PROMPT_TMPL = """# Task: Perform Adversarial Code Review of a Pull Request

You are an independent reviewer running an adversarial review of a single pull request.

## Strict Isolation Rules
1. Read the `adversarial-code-review` skill ONLY from: `__RUN_DIR__/skill/SKILL.md`.
   Do NOT read any skill copy in `~/.claude`, `~/.agents`, `~/.gemini`, or anywhere else.
2. Work ONLY inside `__RUN_DIR__`. Do NOT access any other directory, git checkout, or external files.
3. Do NOT run `git`, `gh`, `curl`, or any network command. Do NOT launch subagents.
4. Do NOT publish anything or ask about publishing; output the complete chat review report directly to `__RUN_DIR__/review.md`.

## Inputs in `__RUN_DIR__`
- `TASK.md` — the pull request metadata (title, revision tuple, description).
- `change.diff` — the complete unified diff of the pull request.
- `before/` — the changed files before the pull request.
- `after/` — the changed files after the pull request.

## Output
Follow `__RUN_DIR__/skill/SKILL.md` strictly (Result line, Revision line, Findings with `blocking`/`non-blocking` and `Confidence`, max 3 non-blocking) and write the complete review report to `__RUN_DIR__/review.md`.
Reply concisely with the path to `__RUN_DIR__/review.md` and the Result line.
"""

(PROMPTS / "v4_final_review_template.md").write_text(FR_PROMPT_TMPL, encoding="utf-8")
(PROMPTS / "v5_acr_template.md").write_text(ACR_PROMPT_TMPL, encoding="utf-8")

# Build V4 and V5 run dirs with opaque names (r_v4_01 .. r_v4_12, r_v5_01 .. r_v5_10)
manifest = []
v4_schedule = [
    # Neon on all 4 tasks × 2 arms (8 Neon)
    ("FR1_pos_ts", "fr_base", "neon"), ("FR1_pos_ts", "fr_H06", "neon"),
    ("FR2_pos_go", "fr_base", "neon"), ("FR2_pos_go", "fr_H06", "neon"),
    ("FR3_quiet_ts", "fr_base", "neon"), ("FR3_quiet_ts", "fr_H06", "neon"),
    ("FR4_quiet_go", "fr_base", "neon"), ("FR4_quiet_go", "fr_H06", "neon"),
    # Opus on 2 tasks (1 pos Go + 1 quiet TS) × 2 arms (4 Opus)
    ("FR2_pos_go", "fr_base", "opus"), ("FR2_pos_go", "fr_H06", "opus"),
    ("FR3_quiet_ts", "fr_base", "opus"), ("FR3_quiet_ts", "fr_H06", "opus"),
]
for i, (pack, arm, model) in enumerate(v4_schedule, 1):
    rid = f"rv4_{i:02d}"
    rdir = RUNS / rid
    if rdir.exists():
        shutil.rmtree(rdir)
    shutil.copytree(PACKS / pack, rdir)
    shutil.copytree(SKILLS / arm, rdir / "skill")
    manifest.append({"run_id": rid, "suite": "V4_H06", "task": pack, "arm": arm, "model": model, "run_dir": str(rdir)})

v5_schedule = [
    # Neon on all 3 tasks × 2 arms (6 Neon)
    ("ACR1_pos_ts", "acr_base", "neon"), ("ACR1_pos_ts", "acr_H09", "neon"),
    ("ACR2_pos_go", "acr_base", "neon"), ("ACR2_pos_go", "acr_H09", "neon"),
    ("ACR3_quiet_go", "acr_base", "neon"), ("ACR3_quiet_go", "acr_H09", "neon"),
    # Opus on 2 tasks (1 pos TS + 1 quiet Go) × 2 arms (4 Opus)
    ("ACR1_pos_ts", "acr_base", "opus"), ("ACR1_pos_ts", "acr_H09", "opus"),
    ("ACR3_quiet_go", "acr_base", "opus"), ("ACR3_quiet_go", "acr_H09", "opus"),
]
for i, (pack, arm, model) in enumerate(v5_schedule, 1):
    rid = f"rv5_{i:02d}"
    rdir = RUNS / rid
    if rdir.exists():
        shutil.rmtree(rdir)
    shutil.copytree(PACKS / pack, rdir)
    shutil.copytree(SKILLS / arm, rdir / "skill")
    manifest.append({"run_id": rid, "suite": "V5_H09", "task": pack, "arm": arm, "model": model, "run_dir": str(rdir)})

(BASE / "results" / "v4_v5_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print(f"Prepared {len(manifest)} V4+V5 review run dirs.")
