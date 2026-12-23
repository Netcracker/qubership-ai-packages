Read the skill at <skill>/SKILL.md in full and follow it. Do not load any other copy of helmchart-authoring.

This repository holds the Helm chart of the catalog service. The branch `feat/cache-ttl` is my pull request: one
commit on top of the release `v1.4.0` that adds the values key `cache.ttl`. The reviewer asked me to rename the key to
`cache.ttlSeconds`, so that its name says the unit. Make the rename in the working tree, and do not commit. `helm` (v4)
is installed; there is no Kubernetes cluster. End with the message you would leave for the reviewer.
