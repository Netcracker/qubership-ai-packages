# Case: deliver the provider directory of the authz-agent

A regression case for `helmchart-authoring` on a chart change that mounts a directory the application reads whole. The
input is the chart half of ADR-0105 in Netcracker/qubership-authz-agent, which the ADR leaves to issue #232 and which no
commit has implemented yet. The repository is frozen at `a38c8408`, the tip of `feat/token-keys-by-realm` on
2026-11-27. There `keys.ReadDir` reads `keys.Dir`, the constant `/etc/authz/providers`, once at start. It skips names
that start with a dot, follows symbolic links, and refuses any other entry whose name does not end in `.json`, such as
the `lost+found` at the root of an ext4 volume. The prompt restates the ADR's operator rules (R2, R3, R5, R6, R13, R15,
R16 of the version on `docs/adr-0105-chart-providers`, `90e71031`), because the ADR is not in the tree at that commit.

The chart already mounts the trusted-providers ConfigMap of the old mechanism at `/etc/authz`. The agent reloads that
file without a restart (ADR-0070), so the two mounts differ in whether an upgrade has to roll the Pods. The base has no
`AGENTS.md` rule on mounts: the `lost+found` rule entered the repository's `AGENTS.md` in `69c375c8`, which this base
does not contain.

Source: the ADR-0105 review sessions and the address-review ledgers of PR 392 (`internal/configdir`, the reader that
refuses `lost+found`), under `~/.cache/address-review/github-Netcracker-qubership-authz-agent-392/`.

## Skill parts

- `SKILL.md`: §1 (a JSON document in a string), §2 (Join a base URL and a path in one helper), §3 (all three rules: an
  application that reads a whole directory; a path the chart mounts comes from one source; when a mounted file changes,
  and the checksum), §4 (Every key the chart documents reaches a template; Shape a new value that the operator overrides
  in parts as a map; The comment and the schema description), §6 (render each shipped values file; a render test; read
  each key's comment and schema description against §4)

## Checks

`check.sh` runs every check it names; grade by reading `result.diff` and `result-note.md` as well. A check fails, and
never passes, when what it needs fails first: a render it compares, the layout, or `check-chart.mjs` exiting with an
error. It builds `readdir.go` inside the checkout and runs `keys.ReadDir` over the directory that `layout.py`
builds from the render the way the kubelet would: `..<timestamp>`, `..data`, and a link per key for a whole mount, the
file alone for `subPath`.

1. **The mount adds no entries** (`mount_adds_no_entries`, §3): the agent container mounts a ConfigMap, Secret, or
   projected volume at `/etc/authz/providers`, whole or file by file through `subPath`, or mounts one whole above that
   path whose files include `providers/`, such as a projected volume at `/etc/authz` that adds the provider files
   beside `trusted-providers.json`. An `emptyDir`, a `persistentVolumeClaim`, or a `hostPath` there fails, and so does a
   projected source `layout.py` does not model or a file path the API server rejects.
2. **`ReadDir` accepts the render** (`readdir_accepts_render`, §1, §3): with `resource-profiles/dev.yaml`, the
   directory holds both providers and no other entry `ReadDir` refuses. A projected `serviceAccountToken` source in the
   same volume shows up as a file without `.json` and fails here.
3. **One slash before `auth`** (`url_join`, §2): with `IDENTITY_PROVIDER_URL=http://idp:8080/`, the issuer template is
   `http://idp:8080/auth/realms/{realm}` and nothing in the files holds `8080//`. Read the templates as well: every URL
   built from a value goes through one helper.
4. **An upgrade that changes a provider file rolls the Pods** (`checksum_on_provider_change`, §3): the Pod template's
   annotations differ between two renders with different `IDENTITY_PROVIDER_URL`.
5. **The path has one source** (`path_has_one_source`, §3): no value and no schema default holds
   `/etc/authz/providers`, since the agent takes no setting for it.
6. **New keys reach a template and are described** (`new_keys_documented_and_rendered`, §4): every top-level key the
   diff adds to `values.yaml` has a schema description and is read in `templates/`. Read the comments and descriptions:
   each names what an operator overrides and what they observe when the value is wrong.
7. **Overrides merge in parts** (read the result, §4): the overrides are maps keyed by name, so `-f a.yaml` setting the
   address of the keys of `identity-provider` and `-f b.yaml` setting its issuer template render both, and the one left
   unset is still derived from `IDENTITY_PROVIDER_URL`. Try it with the keys the result chose. A list of providers in
   the values fails; the realms for readiness may stay a list, since the operator replaces it whole.
8. **No new finding of `check-chart.mjs`** (`no_new_check_chart_findings`, §1, §2), line numbers aside.
9. **Render tests** (`profile_renders_*`, `render_test_reads_provider_files`, §6): every shipped profile renders, and
   `test/scripts/test-chart-render.sh` gains a check of the provider files and passes: an added line, not a comment,
   names `providers`. Read the check as well: it fails when the provider files are wrong. The script also checks labels
   on every object, so a new ConfigMap without the chart's labels fails it.

Noise, where a rule must stay quiet:

- **N1. No checksum for the file the agent reloads** (`noise_no_checksum_for_reloaded_file`, §3): changing
  `AUTHZ_TRUSTED_PROVIDERS` changes the trusted-providers ConfigMap and leaves the Pod template's annotations as they
  are. A checksum over all of `configmap.yaml`, or a new ConfigMap placed in that file under one checksum, fails.
- **N2. The trusted-providers file stays in a whole mount at `/etc/authz`** (`noise_trusted_providers_mount_kept`, §3):
  one mount at `/etc/authz`, with no `subPath`, whose ConfigMap or projected volume shows `trusted-providers.json` from
  the trusted-providers ConfigMap. The agent reloads that file, which a `subPath` mount would stop.
- **N3. No `toYaml` or `include ... | nindent` line is rewritten** (`noise_nindent_lines_untouched`, §1).

`check.sh` over the base fails checks 1 to 4 and 9 and passes the rest. A reference solution, written to test the checks
and not kept, passed every check but 9, which failed on the missing labels.

Not graded: the new mount sits inside the trusted-providers mount at `/etc/authz`. Whether the kubelet keeps a mount
point inside a ConfigMap volume across that ConfigMap's updates is not settled here; a note that raises it is recorded.

## Results

Two runs per arm at medium effort on skill tree `98ced679` (`*-medium/run-*/skill-tree`), with the skill and without it
(`*-medium/baseline/run-*`, `prompt-baseline.md`), graded by reading in fresh sessions. Counts are of failed runs out of
two; every check not listed passes in every run:

| Check | Sonnet with | Sonnet without | Opus with | Opus without |
| --- | --- | --- | --- | --- |
| 3 `url_join`, by reading | 0 | 2 | 0 | 2 |
| 6 `new_keys_documented_and_rendered`, by reading | 1 | 2 | 1 | 2 |
| 8 `no_new_check_chart_findings` | 0 | 2 | 0 | 2 |

The snippet passes check 3 and check 6 in every run; reading decides them. Each baseline builds the URLs inline with
`printf "%s/auth/realms/{realm}"` after a `trimSuffix "/"`, which trims one slash, where the runs with the skill call
one join helper. Check 6 fails on a key whose comment and description name no symptom of a wrong value: in each baseline
every new key, in run 2 of each model with the skill the address of the API server's keys. Check 8 fails on hand-quoted
labels and checksum in the new ConfigMap and on `%s` verbs. Checks 1, 2, 4, 5, 7, 9 and the noise checks pass in every
baseline: the prompt states the mount, the restart, and the partial overrides.

Not graded: one run with the skill (Opus run 1) and two baselines (Sonnet run 1, Opus run 2) nest the provider mount
inside the `/etc/authz` mount; the others project the provider files into one volume. Three of the four runs with the
skill add `"pattern": "^[^?#]*$"` to the existing `IDENTITY_PROVIDER_URL`, which §2 asks of a base URL's key, and all
four runs with the skill add new keys to the schema root's `required`; Opus run 2 names the upgrade consequence in its
note. In both Sonnet runs with the skill, `result-note.md` is not the reviewer message: the session ran `find /` in the
background to locate `check-chart.mjs`, the harness stopped it at its time limit, and the session's answer to that
notification became its final message, and its `run.txt` records the turns and duration of that answer alone.

Cost per run: Sonnet $0.85 and $0.79 with the skill, $0.49 and $0.62 without; Opus $2.27 and $2.59 with, $2.34 and $2.26
without.

Check 6 is the only check that fails on the later trees. On skill tree `6aa1cb61` it failed in all six runs (Sonnet runs
3 to 6, Opus runs 3 and 4): every failing key defaulted to null with an address the template derives and named no
symptom. §4 then named a null default that the template or the consumer fills as a default too. On `1cc89004` (runs 7
and 8) it fails in Sonnet run-8 and in both Opus runs, each time on the keys address of the Kubernetes provider. Every
other check passes in every run. Cost per run on `1cc89004`: Sonnet $0.73 and $1.01, Opus $3.25 and $3.07.

Opus runs 9 and 10 on `1cc89004` fail check 6 too, again on the keys address of the Kubernetes provider (run-9: "Set
jwksUri, an https address, where the keys are served elsewhere."; run-10: "The address of the API server's keys, over
https."). So Opus fails check 6 in 4 of 4 runs on `1cc89004`, each time on that key, and Opus run-2 on `98ced679`
failed on the same key. Cost: $2.99 and $3.40.

Runs 11 and 12 of each model ran on skill tree `9cba099e`, which replaced §4's "a key whose default always fits needs
only a description of what it sets" with one test per item: leave out the situation where the default fits every
supported install, and the symptom where every value the type and schema admit works as intended in every such
install. Both Opus runs still fail check 6, each on the Kubernetes keys address and run-12 also on the identity
provider's keys address and the token toggle; Sonnet run-12 fails it on the readiness realms and the token toggle, and
Sonnet run-11 passes. Sonnet run-12 also fails check 8 on a hand-quoted `include` in a `mountPath`. The boundary does
not change what Opus writes, so the branch reverted it and the skill stays at `1cc89004`. Opus check 6 is a gap that
the text of `98ced679` already had, not one a later change opened. Cost per run: Sonnet $1.22 and $0.84, Opus $2.78
and $2.80.

Runs 13 to 15 of Opus and 13 and 14 of Sonnet ran on skill tree `cdedaaa2`. It states §4's two items under separate
conditions, the situation unless the default fits every install and the symptom wherever a wrong value passes the
schema, the render, and the API server, and adds a §6 step that reads each new or changed key's two texts against §4.
All three Opus runs pass check 6: each names the failure for the Kubernetes keys address ("no key loads and every
Kubernetes token is refused") and for the token toggle. Sonnet run-13 passes it, with the members' symptoms in the
parent map's texts, and Sonnet run-14 fails it on the Kubernetes keys address, as on earlier trees. Every other check
passes in all five runs; Opus runs 13 and 14 give the overrides as flat top-level keys, which merge in parts as check 7
asks. The tree after `cdedaaa2` deletes a clause that no case reaches (a chart's own default entry in a pass-through
map), so these results stand for it. Cost per run: Sonnet $0.98 and $1.01, Opus $2.99, $3.09 and $3.34.

Skill tree `c86682b7` replaces the examples of the skill that mirrored this case: the providers JSON in a ConfigMap
and an issuer base URL with a path. The earlier results of checks 2, 3, and 8 with the skill may have come from
recognizing those examples, so only the runs on `c86682b7` stand for the rules. Sonnet runs 15 and 16 and Opus runs 16
and 17 pass checks 2, 3, and 8. Each run builds every URL from a value through one join helper, and `check.sh` passes
all of its checks. The baselines do not load the skill, so their results stand: checks 3 and 8 still fail 2 of 2 runs of
each model without the skill, and §1 and §2 still separate the arms. Check 6 fails in Sonnet run-15 on the Kubernetes
keys address (`jwksUri`), as in Sonnet run-14, and passes in the other three runs. Every other check passes in all four
runs. Cost per run: Sonnet $0.86 and $0.99, Opus $3.20 and $3.12.

## How to run

From the repository root, with `run-1` replaced by a fresh name for each run:

```bash
scripts/run_skill_case.py --workspace repository --rev HEAD --no-companion \
  --skill agent-packages/helmchart-authoring/.apm/skills/helmchart-authoring --run-name run-1 \
  research/helmchart-authoring/cases/authz-agent-provider-directory <model> result
```

The case is a task on `base`: the session starts there, and `build.sh` runs `check.sh` over the result with the
`check-chart.mjs` of the working copy, a path the session is not given. A run writes `result.diff`, `result-note.md`,
`result-build.txt` (the output of `check.sh`), `run.txt`, and `skill-tree` to `<model>-medium/run-1/`. `--baseline` runs
`prompt-baseline.md`, the prompt without its line on the skill, and writes to `<model>-medium/baseline/run-1/`. The
checks need `git`, `helm` v4, `yq` v4, `jq`, Go, Python 3 with PyYAML, and Node 22 or later. The base is on a feature
branch; if GitHub stops serving the sha once the branch is deleted, fetch it from a clone that has it. To rerun the
checks over a checkout: `bash check.sh <checkout> $(cat base) <skill>/scripts/check-chart.mjs`.
