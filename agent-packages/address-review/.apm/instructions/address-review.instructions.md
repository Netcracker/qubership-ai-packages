---
description: "Trigger for the address-review skill: load it before the first fix for the findings of a pull or merge request review, also where fixing them is one step of a larger task."
applyTo: "**"
---

Before the first fix for the findings of a review of a pull or merge request, load `address-review`. That covers the
output of a review skill, a pasted report, review threads, and a review this session ran itself, also where fixing the
findings is one step of a larger task or the task does not name the skill. Loading `root-cause-fix` alone does not
replace it: `address-review` loads that skill itself. What the task already decides, such as which findings to fix, what
is out of scope, and whether to push or reply, still holds. The skill is not needed where every finding to fix is a typo
or a rewording that leaves the meaning as it was. Nor is it needed for findings that a skill run still under way handles
by its own steps, such as a round of `cross-review` or the independent review of `address-review`, or for those of a
`final-review` of your own change.
