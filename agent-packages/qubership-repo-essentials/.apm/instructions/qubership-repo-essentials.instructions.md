---
description: Backward compatibility of released contracts.
applyTo: "**"
---

## Backward compatibility

A contract is released once consumers can rely on it in a published or deployed version. Contracts include APIs for
external callers, CLI flags, configuration keys, Helm values, CR fields, environment variables, defaults, stored data,
and wire formats.

For released contracts, keep existing callers (including clients compiled against earlier releases) and configurations
working unchanged. For example, keep a flag's old name as a deprecated alias or make new behavior opt-in to preserve
defaults.

Remove a released contract only in a new major version after at least 3 years of deprecation. Count from the first
release whose notes or code marked it deprecated. If you can't verify both conditions or the task conflicts with this
policy, ask the maintainer before proceeding unless the user explicitly requested that specific removal.
