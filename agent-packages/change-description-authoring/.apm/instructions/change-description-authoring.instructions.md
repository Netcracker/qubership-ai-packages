---
description: "Trigger for the change-description-authoring skill: load it before writing the commit message, the pull request title or description, or the changelog entry for a change."
applyTo: "**"
---

Before writing the commit message, the pull request title or description, or the changelog or release-note entry for a
change, load `change-description-authoring`, and with it the developer-style skill of the language the text is written
in (`english-developer-style` for English). A task that ends in a commit reaches this point: load it when the code is
done and before `git commit`. Also load it to rewrite, review, or compare any of these, or to decide whether a change
needs a changelog entry.
