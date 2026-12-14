---
description: Tool versions that commands in user-facing documentation may rely on.
applyTo: "**"
---

## Tool versions

For each command you add or edit in a documented user workflow, identify the baseline tool version. Include commands
in scripts and Make targets users run.

Use the version the project pins for that command through a wrapper, container image, or other mechanism. Otherwise,
use the minimum declared in the project's prerequisites, manifests, or toolchain files. Use a CI matrix entry only
if the project identifies it as the minimum. If the project declares no minimum, use the highest stable version
available a year ago. If you can't verify release dates, rely on behavior you know was available by then.

Review the command against the baseline's documented behavior. If a flag or default is unclear, consult the release
notes when available. If the baseline lacks a feature or you can't confirm support, use an older form that preserves
the intended behavior. If none does, detect the feature and provide a compatible fallback. If neither works, ask
before raising the minimum unless the user already requested the increase.

Document any new minimum in the prerequisites or, if there's no such section, alongside the documented command.
