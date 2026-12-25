# Axis: Helm charts

Does every value an operator sets in the chart reach the manifest as set, or fail the render with a message naming the
key, and does an upgrade with the operator's own values files keep meaning what it meant? Load `helmchart-authoring`;
its rules are this axis's rulebook.

Some of those rules belong to other axes, and this axis leaves them there. The shape of the values (member names, a map
or a list), the keywords of `values.schema.json` other than the type that §1 of `helmchart-authoring` asks for to keep a
value as set, and an old key that a values file still sets and the chart accepts silently belong to formats. Whether a
released key may be removed or change its meaning at all belongs to compatibility. What a `fail` or `required` message
carries belongs to telemetry, and which render tests the change owes belongs to tests.

## Check

Run the other rules of `helmchart-authoring` over the templates, helpers, and values files the change adds or changes,
and over the templates that render a values key the change adds, renames, or removes:

- Render the chart with `helm template` and the values files the repository ships, and once more for each branch of a
  toggle that the change adds or whose guarded lines it changes. Quote the rendered lines a finding rests on.
- Run the skill's `scripts/check-chart.mjs` over the chart, from the skill's installed directory, as its §1 shows. An
  exit status that §1 gives to an error of the run is not a finding: fix the run, or record in the coverage file that
  the check did not run. Read each changed `{{ }}` the script cannot see.
- For each values key the change adds, renames, or removes, find every template, schema description, comment, and
  README entry that names it.
- For each dependency the change adds, removes, or edits in `Chart.yaml`, compare the manifests rendered before and
  after the change, and check that every values key meant for a subchart reaches it, and that none is left for a
  subchart the change removes. The chart's own `version`, `appVersion`, or description needs no such comparison unless a
  template renders it.
- For each volume mount the change adds or moves, find what the application reads in that directory and where it takes
  the path from.

## Not a finding

A chart the change does not touch. A template line the change leaves as it was, unless the change makes it render a
value it did not render before. Where the change follows a break that the chart's existing templates repeat
throughout, record one finding for the pattern, not one per template.

## Severity

A value the operator sets that reaches a running Pod other than as set, with no render failure, is `major`: a string
rendered as a number or truncated, a documented key no template renders, a config change that leaves the Pods running
the old file. So is a mount of a volume root in a directory the application reads whole and refuses unknown entries in.
A render that fails in YAML parsing, with no message naming the key, is `minor`. A URL joined at its call site is
`minor`, and `major` where the rendered URL is wrong, such as a double slash after a value the chart ships or documents
that ends in one.
