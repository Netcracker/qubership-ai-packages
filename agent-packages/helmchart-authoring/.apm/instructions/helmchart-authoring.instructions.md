---
description: "Trigger for the helmchart-authoring skill: load it before writing, editing, or reviewing a Helm chart's templates, helpers, values files, or values schema."
applyTo: "**/{Chart.yaml,values*.yaml,values*.yml,*-values.yaml,*-values.yml,values.schema.json,templates/**/*.yaml,templates/**/*.yml,templates/**/*.tpl,templates/**/*.json,templates/**/*.txt}"
---

Load `helmchart-authoring` before writing, editing, or reviewing a Helm chart: a template or a helper under
`templates/`, `values.yaml` or another values file the chart ships, or `values.schema.json`. A coding task reaches this
point as soon as it adds, renames, or removes a values key, or changes how a template renders a value or mounts a
volume.
