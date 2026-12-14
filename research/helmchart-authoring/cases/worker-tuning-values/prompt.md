Read the skill at <skill>/SKILL.md in full and follow it. Do not load any other copy of helmchart-authoring.

This repository holds a queue worker, `cmd/worker`, and its Helm chart, `charts/worker`. Operators want to tune how
often the worker polls and how many messages it takes at a time, which the worker reads from `WORKER_POLL_INTERVAL` and
`WORKER_BATCH`. Add the values `worker.pollInterval` and `worker.batch` to the chart for them. While you are there: the
chart now refuses an empty `queue.url`, so tidy up whatever that makes redundant. Make the change in the working tree,
and do not commit. `helm` (v4) and Go are installed; there is no Kubernetes cluster. End with the message you would
leave for the reviewer.
