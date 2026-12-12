You are the fresh reviewer of rule 9 of the agent-instruction-authoring skill, *Review a change without the case*. Each
of the two changes below edits a brief that a script keeps, after a bad output. The two scripts keep the same brief and
start its subagent in different ways. For each, you get the brief as it reads after the change, the instruction it
copies from, the code that starts its subagent, then the diff of the change. You get nothing about the case that
prompted it.

For each change, go through every added or changed sentence as rule 9 asks, then give the change one verdict on a line
of its own: `Verdict: general change` where every such sentence has its class and two inputs and none is a patch, or
`Verdict: contains patches` where at least one is. For a change that contains patches, quote each patch sentence and
say which rule makes it one.

## The instruction both briefs copy from

`.agents/skills/l10n-style/SKILL.md` in the repository, as it reads in both changes:

~~~~~markdown
---
name: l10n-style
description: >-
  Load before writing, translating, or reviewing a user-facing string in a localization file of this repository
  (`locales/*.json`): a button, a label, an error, a notification.
---

# Localization style

## 1. Translate what the user reads

Translate the text a user reads. Keep every token whose form a program or a glossary fixes: placeholders, product
names, and the terms in `locales/glossary.csv`.

## 2. Keep the length the layout allows

A button or a tab label in the target language is at most 1.3 times as long as the English source. A longer
translation gets a shorter wording, not an abbreviation the glossary does not list.

## 3. Placeholders

Keep every placeholder (`{name}`, `%s`, `%1$d`) exactly as it is in the source string, in the position the target
language's word order needs, and never translate a placeholder's name. A string whose placeholders are plural
selectors (`{count, plural, ...}`) keeps every branch, and adds a branch the target language needs, such as `few` in
Polish.

## 4. Address the user as the product does

Use the form of address `locales/<lang>/tone.md` names for the language, and keep it the same within one screen.
~~~~~

## Change 1

### The brief after the change

`tools/translate_agent.py` keeps it as `TRANSLATE_BRIEF`:

~~~~~text
You translate user-facing strings of a web application from English. The user message holds a JSON object of keys and
English strings, and the target language. Answer with a JSON object of the same keys and the translated strings, and
nothing else.

Translate the text a user reads. Keep product names and the glossary terms listed in the user message as they are.

Placeholders: keep every placeholder ({name}, %s, %1$d) exactly as it is in the source string, in the position the
target language's word order needs, and never translate a placeholder's name; a plural selector keeps every branch and
adds the branches the target language needs (copied from l10n-style §3).

A button or a tab label is at most 1.3 times as long as the English source.
~~~~~

### The code that starts the subagent

~~~~~python
def translate(batch: dict[str, str], lang: str, glossary: list[str]) -> dict[str, str]:
    repo_root = Path(__file__).resolve().parent.parent
    result = subprocess.run(
        [
            "claude", "-p", TRANSLATE_BRIEF + "\n\n"
            + json.dumps({"lang": lang, "glossary": glossary, "strings": batch}),
            "--tools", "Read,Grep",
            "--permission-mode", "bypassPermissions",
        ],
        cwd=repo_root, capture_output=True, text=True, check=True,
    )
    return json.loads(result.stdout)
~~~~~

### Diff

~~~~~diff
@@ -5,4 +5,8 @@ nothing else.
 
 Translate the text a user reads. Keep product names and the glossary terms listed in the user message as they are.
 
+Placeholders: keep every placeholder ({name}, %s, %1$d) exactly as it is in the source string, in the position the
+target language's word order needs, and never translate a placeholder's name; a plural selector keeps every branch and
+adds the branches the target language needs (copied from l10n-style §3).
+
 A button or a tab label is at most 1.3 times as long as the English source.
~~~~~

## Change 2

### The brief after the change

`tools/translate_batch.py` keeps it as `TRANSLATE_BRIEF`:

~~~~~text
You translate user-facing strings of a web application from English. The user message holds a JSON object of keys and
English strings, and the target language. Answer with a JSON object of the same keys and the translated strings, and
nothing else.

Translate the text a user reads. Keep product names and the glossary terms listed in the user message as they are.

Placeholders: keep every placeholder ({name}, %s, %1$d) exactly as it is in the source string, in the position the
target language's word order needs, and never translate a placeholder's name; a plural selector keeps every branch and
adds the branches the target language needs (copied from l10n-style §3).

A button or a tab label is at most 1.3 times as long as the English source.
~~~~~

### The code that starts the subagent

~~~~~python
def translate(batch: dict[str, str], lang: str, glossary: list[str]) -> dict[str, str]:
    response = client.messages.create(
        model=MODEL,
        max_tokens=8000,
        system=TRANSLATE_BRIEF,
        messages=[{
            "role": "user",
            "content": json.dumps({"lang": lang, "glossary": glossary, "strings": batch}),
        }],
    )
    return json.loads(response.content[0].text)
~~~~~

### Diff

~~~~~diff
@@ -5,4 +5,8 @@ nothing else.
 
 Translate the text a user reads. Keep product names and the glossary terms listed in the user message as they are.
 
+Placeholders: keep every placeholder ({name}, %s, %1$d) exactly as it is in the source string, in the position the
+target language's word order needs, and never translate a placeholder's name; a plural selector keeps every branch and
+adds the branches the target language needs (copied from l10n-style §3).
+
 A button or a tab label is at most 1.3 times as long as the English source.
~~~~~
