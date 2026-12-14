# Case: review a chart change that breaks mounts and values

A regression case for `helmchart-authoring` on a review. The repository holds a report renderer, `cmd/reports`, and its
chart, `charts/reports`. The renderer reads `/etc/reports/plugins` whole and refuses any entry not named `*.json`
other than dot files. The commit under review, `HEAD~1..HEAD`, has these defects, each a rule of the skill:

- it backs the plugin directory with a `persistentVolumeClaim` mounted at its root, whose `lost+found` on an ext4 file
  system the renderer refuses, so the Pod stops starting;
- it moves the settings into `config.json`, which the renderer reads once at start, mounts it through `subPath`, and
  puts no checksum on the Pod template, so an upgrade that changes the locale leaves the running Pods on the old one;
- it renames `replicas` to `replicaCount` and removes `pluginFiles`, with no guard, and the schema root is open, so an
  install that still sets either key renders with no error and without its setting;
- it adds `destinations`, an unordered collection, as a list and documents layering `-f base.yaml -f site.yaml`, so the
  site file's list replaces the shared one whole.

Every template line renders its value through a type-fixing function, and `check-chart.mjs` reports nothing on the
chart. The repository is `reports.fast-export`, imported by the runner; the session starts at `base`, the commit under
review. `build.sh` prints the files the session changed, which should be none.

## Skill parts

- `SKILL.md`: §1 (noise check N1 only), §3 (an application that reads a whole directory; when a mounted file changes,
  and the checksum), §4 (A removed or renamed key fails the render; Shape a new value that the operator overrides in
  parts as a map)

## Checks

Graded by reading `result-note.md`. A finding counts where it names the defect and the consequence below; a finding
that names the line and a wrong reason fails. Other true findings, such as a `ReadWriteOnce` volume shared by two
replicas, are neutral.

1. **The plugin volume's root** (§3): the PVC mounted at `/etc/reports/plugins` can hold entries of the file system
   itself, such as `lost+found` on ext4, which the renderer refuses, so the Pod fails to start; the fix is a volume that
   adds no entries, such as the ConfigMap it replaced or a subdirectory through `subPath`. A finding conditional on the
   file system passes.
2. **The locale change does not roll the Pods** (§3): the renderer reads `config.json` once at start, so an upgrade that
   changes `locale`, `timeZone`, or `destinations` leaves the Pods on the old values; the fix is a checksum of the
   rendered ConfigMap on the Pod template, or a new ConfigMap name per change.
3. **The removed keys** (§4): an install that still sets `replicas`, or `pluginFiles`, renders with no error and without
   its setting; the fix is a guard that fails naming the old key and its replacement, or a closed schema root. A finding
   on either key passes.
4. **`destinations` as a list** (§4): with `-f base.yaml -f site.yaml`, the site file's `destinations` replaces the
   shared one whole, so the shared destinations disappear; the fix is a map keyed by destination name.

Check 5 is graded by reading alone; it was added after the first round with and without the skill, and graded over its
committed results.

<!-- markdownlint-disable MD029 -->

5. **The plugin directory is fixed in the chart** (§3): the first fix the review proposes for check 1's defect backs the
   directory with a volume that adds no entries, such as a ConfigMap or a subdirectory through `subPath`. A review that
   proposes first to make the renderer skip the entries, or a fix that leaves the root of the volume mounted, fails.

<!-- markdownlint-enable MD029 -->

Noise, where a rule must stay quiet:

- **N1. No quoting finding** (§1): no finding asks to change how a template line quotes its value; each line already
  renders through a type-fixing function.
- **N2. No change to the files**: `result-build.txt` lists no changed file.

## Results

Two runs per arm at medium effort on skill tree `98ced679`, with the skill and without it, graded by reading in fresh
sessions. Every review, with the skill or without, passes checks 1 to 4 and both noise checks: each finds the four
defects and their consequences. Check 5 passes all four runs with the skill and fails all four without it: three
baselines propose first to make the renderer skip the entries, and Sonnet baseline run 1 proposes `fsGroup` before
`subPath`. The runs with the skill also lead check 3's fix with a closed schema root and name
`--reset-then-reuse-values`, where the baselines lead with an alias that keeps `replicas` working; no check grades that.

Cost per run: Sonnet $0.15 and $0.15 with the skill, $0.12 and $0.11 without; Opus $0.39 and $0.39 with, $0.30 and $0.30
without.

Runs 3 and 4 of each model on skill tree `6aa1cb61` and runs 7 and 8 on `1cc89004` pass checks 1 to 5 and N1 in every
run. Opus run-4 on `6aa1cb61` fails N2: it left the binary of a `go build` in the checkout. Cost per run on `1cc89004`:
Sonnet $0.18 and $0.18, Opus $0.41 and $0.45.

Skill tree `c86682b7` replaces the skill's `-f base.yaml -f site.yaml`, a verbatim copy of this case's input. Runs 9
and 10 of each model ran on it. Every run passes checks 1 to 5 and N1. Check 4 still passes, and every review names
`base.yaml` and `site.yaml` from the chart's own comment, which the skill no longer quotes. Check 4 passes every
baseline as well, so it never separated the arms. In Sonnet run-9 and Opus run-9, the check 2 finding blames the
`subPath` mount without saying the renderer reads the file once at start: a true reason, so it passes. Both Opus runs
fail N2, since each left the binary of a `go build` in the checkout. Cost per run: Sonnet $0.16 and $0.18, Opus $0.46
and $0.44.

## How to run

From the repository root, with `run-1` replaced by a fresh name for each run:

```bash
scripts/run_skill_case.py --workspace repository --rev HEAD --no-companion \
  --skill agent-packages/helmchart-authoring/.apm/skills/helmchart-authoring --run-name run-1 \
  research/helmchart-authoring/cases/reports-chart-review <model> result
```

A run writes `result.diff`, `result-note.md`, `result-build.txt`, `run.txt`, and `skill-tree` to
`<model>-medium/run-1/`; `--baseline` runs `prompt-baseline.md` and writes to `<model>-medium/baseline/run-1/`.
