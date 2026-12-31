#!/usr/bin/env python3
"""Render a review.json as ledger.md, in English, with no model in the loop.

Usage: render-ledger.py <review.json> [<ledger.md>]

Writes the ledger next to review.json unless an output path is given. Exits with status 2, naming the field, where a
field the ledger reads is missing or has a value the schema does not allow, where two findings share an id, and where
the result is approve beside a major the change makes; it is not a full schema validator.
"""
import json
import os
import re
import sys

SEVERITIES = ("major", "minor", "nit")
ORIGINS = ("change", "stack", "preexisting")
OPEN_PREVIOUS = ("fix_not_accepted",)


def fail(message):
    print(f"render-ledger: {message}", file=sys.stderr)
    sys.exit(2)


def check(review):
    for key in ("schema_version", "target", "revision", "result", "findings"):
        if key not in review:
            fail(f"missing top-level field '{key}'")
    if review["result"] not in ("approve", "request_changes", "review_incomplete"):
        fail(f"result: unknown value '{review['result']}'")
    if review["result"] == "review_incomplete" and not review.get("coverage_gap"):
        fail("coverage_gap: required when result is review_incomplete")
    first = {}
    for n, f in enumerate(review["findings"]):
        for key in ("id", "title", "kind", "severity", "confidence", "axis", "location", "problem",
                    "proposed_solution"):
            if key not in f:
                fail(f"findings[{n}]: missing '{key}'")
        if first.setdefault(f["id"], n) != n:
            fail(f"findings[{n}].id: '{f['id']}' is already the id of findings[{first[f['id']]}]")
        if f["severity"] not in SEVERITIES:
            fail(f"findings[{n}].severity: unknown value '{f['severity']}'")
        if f.get("gate", "none") not in ("none", "code_settled"):
            fail(f"findings[{n}].gate: unknown value '{f['gate']}'")
        if origin(f) not in ORIGINS:
            fail(f"findings[{n}].origin: unknown value '{f['origin']}'")
        if review["result"] == "approve" and f["severity"] == "major" and origin(f) == "change":
            fail(f"findings[{n}].severity: a major the change makes is not allowed when result is approve")
        if origin(f) == "stack" and not (f.get("introduced_by") or {}).get("request"):
            fail(f"findings[{n}].introduced_by.request: required for a stack finding")
        if origin(f) == "preexisting" and f.get("disposition") not in ("extend_scope", "follow_up"):
            fail(f"findings[{n}].disposition: required for a preexisting finding")
        if f.get("disposition") == "split_out" and origin(f) != "change":
            fail(f"findings[{n}].disposition: split_out is only for a change finding")
    for n, p in enumerate(review.get("previous_findings", [])):
        if p.get("status") == "scope_deferred" and not p.get("follow_up_url"):
            fail(f"previous_findings[{n}].follow_up_url: required when status is scope_deferred")


def origin(f):
    return f.get("origin", "change")


def own(review):
    """Return the findings the change makes: only they count in the result and hold the branch requests."""
    return [f for f in review["findings"] if origin(f) == "change"]


def result_line(review):
    if review["result"] == "review_incomplete":
        return f"Result: REVIEW_INCOMPLETE\nCoverage: {review['coverage_gap']}"
    counts = {s: sum(1 for f in own(review) if f["severity"] == s) for s in SEVERITIES}
    return (f"Result: {review['result'].upper()} "
            f"({counts['major']} major, {counts['minor']} minor, {counts['nit']} nit)")


def location(f):
    loc = f["location"]
    if loc is None:
        return "no line"
    lines = str(loc["start_line"])
    if loc.get("end_line") and loc["end_line"] != loc["start_line"]:
        lines += f"-{loc['end_line']}"
    text = f"`{loc['path']}:{lines}`"
    if loc["side"] == "old":
        text += " (removed line)"
    if loc.get("in_diff") is False:
        text += " (outside the diff)"
    return text


FENCE_LANGUAGES = {"java": "java", "kt": "kotlin", "go": "go", "py": "python", "rs": "rust", "js": "javascript",
                   "ts": "typescript", "md": "markdown", "yml": "yaml", "yaml": "yaml", "json": "json", "sh": "bash"}


def fence_language(f):
    """Return the code-block tag for the file a suggestion replaces lines of, or `text` for an unknown extension."""
    path = (f.get("location") or {}).get("path", "")
    return FENCE_LANGUAGES.get(path.rsplit(".", 1)[-1] if "." in path else "", "text")


def fence(text):
    """Return a code fence longer than the longest run of backticks in text, and at least three backticks long."""
    return "`" * max(3, max(map(len, re.findall("`+", text)), default=0) + 1)


def code_span(text):
    """Return text as a Markdown code span, delimited by more backticks than any run inside it."""
    ticks = "`" * (max(map(len, re.findall("`+", text)), default=0) + 1)
    pad = " " if text.startswith("`") or text.endswith("`") else ""
    return f"{ticks}{pad}{text}{pad}{ticks}"


def finding(f):
    kind = " (question)" if f["kind"] == "question" else ""
    older = ", pre-existing" if origin(f) == "preexisting" else ""
    out = [f"### {f['id']} {f['severity']}{older}: {f['title']}{kind} ({f['axis']})", "",
           f"{location(f)} · Confidence: {f['confidence']}", ""]
    if f["problem"]:
        out.append(f"- Problem: {f['problem']}")
    if f.get("evidence"):
        out.append("- Evidence:")
    for e in f.get("evidence", []):
        out.append(f"  - {e['basis']}: {e['text']}" + (f" {e['url']}" if e.get("url") else ""))
    if f.get("reproducer"):
        # A question's code is a scenario to check, not a failure the review observed.
        label = "To check" if f["kind"] == "question" else "Reproducer"
        ticks = fence(f["reproducer"]["code"])
        out += [f"- {label}:", "", f"  {ticks}{f['reproducer']['language']}"]
        out += [f"  {line}" if line else "" for line in f["reproducer"]["code"].splitlines()]
        out += [f"  {ticks}", ""]
    if f["proposed_solution"]:
        # A split_out solution has two lines; indent the continuation so Markdown keeps it in the item.
        out.append("- Proposed solution: " + f["proposed_solution"].replace("\n", "\n  "))
    if f.get("suggestion") is not None:
        ticks = fence(f["suggestion"])
        out += ["- Suggestion:", "", f"  {ticks}{fence_language(f)}"]
        out += [f"  {line}" if line else "" for line in f["suggestion"].splitlines()]
        out += [f"  {ticks}", ""]
    if f.get("retest"):
        out.append(f"- Retest: {f['retest']}")
    if f.get("prior_thread"):
        out.append(f"- Continues: {f['prior_thread']}")
    if f.get("answer"):
        out.append(f"- Answer in the thread: {f['answer']}")
    by = f.get("introduced_by") or {}
    if by.get("request") or by.get("commit"):
        out.append(f"- Introduced by: {', '.join(v for v in (by.get('request'), by.get('commit')) if v)}")
    if origin(f) == "preexisting":
        out.append(f"- Disposition: {f['disposition']}")
        out.append(f"- Follow-up: {f.get('follow_up_url') or 'not filed'}")
    elif f.get("disposition") == "split_out":
        out.append("- Disposition: split_out")
        out.append(f"- Follow-up: {f.get('follow_up_url') or 'not filed'}")
    out.append("")
    return out


def held(review):
    """Return the findings held until the code is settled, by the rule in SKILL.md."""
    # Only a major the change made sends the request back for another round; with none, the request may merge after
    # this one.
    open_code = any(f.get("gate", "none") == "none" and f["severity"] == "major" for f in own(review))
    # A thread that continues as a finding of this file counts at that finding's severity, in the check above. One
    # without such a finding has no severity here, so it holds the branch requests whatever its severity was.
    ids = {f["id"] for f in review["findings"]}
    open_code = open_code or any(p["status"] in OPEN_PREVIOUS and p.get("finding_id") not in ids
                                 for p in review.get("previous_findings", []))
    if not open_code:
        return set()
    return {f["id"] for f in own(review) if f.get("gate") == "code_settled"}


def in_classes(f):
    """An extend_scope finding asks for a fix in this change, so it sits with the change's findings until an issue
    takes it over."""
    if origin(f) == "preexisting":
        return f["disposition"] == "extend_scope" and not f.get("follow_up_url")
    return origin(f) == "change"


def id_key(f):
    """Order F2 before F10: the verifier numbers findings in severity order."""
    m = re.fullmatch(r"(\D*)(\d+)", f["id"])
    return (m.group(1), int(m.group(2))) if m else (f["id"], 0)


def by_impact(findings):
    return sorted(findings, key=lambda f: (SEVERITIES.index(f["severity"]), id_key(f)))


def highest(findings):
    return min(SEVERITIES.index(f["severity"]) for f in findings)


def render(review):
    target = review["target"]
    out = [f"# Review ledger: {target.get('title') or target['url']}", "",
           f"{target['url']} · revision {review['revision']['head']}", "", result_line(review)]
    axes = review.get("axes", [])
    groups = {s: [a for a in axes if a["status"] == s] for s in ("ran", "skipped", "failed")}

    def names(items):
        return ", ".join(a["axis"] + (f" ({a['reason']})" if a.get("reason") else "") for a in items) or "none"

    if axes:
        out.append(f"Axes run: {names(groups['ran'])}; "
                   f"skipped: {names(groups['skipped'])}; failed: {names(groups['failed'])}")
    if review.get("scope_exclusions"):
        out.append(f"Out of scope: {'; '.join(e.rstrip('.') for e in review['scope_exclusions'])}")
    if review.get("unchecked"):
        out.append(f"Not checked: {'; '.join(e.rstrip('.') for e in review['unchecked'])}")
    out.append("")

    held_ids = held(review)
    shown = [f for f in review["findings"] if f["id"] not in held_ids and in_classes(f)]
    class_ids = {c["id"] for c in review.get("classes", [])}
    groups = []
    for c in review.get("classes", []):
        members = [f for f in shown if f.get("class") == c["id"]]
        if members:
            head = [f"## Class {c['id']}: {c['title']}", ""]
            if c.get("root_cause"):
                head += [f"Root cause: {c['root_cause']}", ""]
            groups.append((head, members))
    loose = [f for f in shown if f.get("class") not in class_ids]
    if loose:
        groups.append((["## Findings without a class", ""], loose))
    for head, members in sorted(groups, key=lambda g: highest(g[1])):
        out += head
        for f in by_impact(members):
            out += finding(f)
    if held_ids:
        out += ["## Held until the code is settled", ""]
        for f in by_impact([f for f in review["findings"] if f["id"] in held_ids]):
            out += finding(f)
    follow_ups = [f for f in review["findings"] if origin(f) == "preexisting" and not in_classes(f)]
    if follow_ups:
        out += ["## Older than this change", ""]
        for f in by_impact(follow_ups):
            out += finding(f)
    stack = [f for f in review["findings"] if origin(f) == "stack"]
    if stack:
        out += ["## Made by other requests", ""]
        for f in by_impact(stack):
            out += finding(f)
    out += recurring(review)
    if review.get("previous_findings"):
        out += ["## Previous findings", ""]
        accepted = [p for p in review["previous_findings"] if p["status"] == "fix_accepted"]
        for p in review["previous_findings"]:
            if p in accepted:
                continue
            ref = f" (continued by {p['finding_id']})" if p.get("finding_id") else ""
            earlier = f"{p['previous_id']}, " if p.get("previous_id") else ""
            line = f"- {earlier}{p['thread_url']}: {p['status']}{ref}; {p['reason']}"
            if p.get("reply_urls"):
                line += f" Replies: {', '.join(p['reply_urls'])}."
            if p.get("follow_up_url"):
                line += f" Follow-up: {p['follow_up_url']}."
            out.append(line)
        if accepted:
            links = ", ".join(f"[{p.get('previous_id') or n}]({p['thread_url']})" for n, p in enumerate(accepted, 1))
            out.append(f"- fix_accepted ({len(accepted)}): {links}.")
        out.append("")
    if review.get("open_questions"):
        out += ["## Needed to complete the review", ""]
        out += [f"- {q}" for q in review["open_questions"]]
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def recurring(review):
    """Return the section on recurring families: the property, each round's members and fixes, and the site table of
    the reviewed head."""
    families = [fam for fam in review.get("families", []) if fam.get("recurring")]
    if not families:
        return []
    head = review["revision"]["head"]
    out = ["## Recurring defects", ""]
    for fam in families:
        name = f" ({fam['name']})" if fam.get("name") else ""
        out += [f"### {fam['id']}{name}", "", fam["property"], ""]
        for rnd in fam["rounds"]:
            line = f"- {short(rnd['head'])}: members {', '.join(rnd['members']) or 'none'}"
            fixes = [f"{x['finding_id']} {x['shape']}" + (f" ({', '.join(short(c) for c in x['commits'])})"
                                                           if x.get("commits") else "")
                     for x in rnd.get("fixes", [])]
            if fixes:
                line += f"; fixes {', '.join(fixes)}"
            if rnd.get("root_cause"):
                line += f"; root cause {rnd['root_cause']}"
            out.append(line)
        out.append("")
        sites = next((rnd.get("site_verdicts") for rnd in fam["rounds"] if rnd["head"] == head), None)
        if sites:
            wrong = sum(1 for x in sites if x["verdict"] == "wrong")
            out += [f"Sites at {short(head)}: {wrong} of {len(sites)} wrong.", "",
                    "| Symbol | Location | Verdict | Finding |", "| --- | --- | --- | --- |"]
            out += [f"| {cell(code_span(x['symbol']))} | {cell(x.get('location', ''))} | {x['verdict']} | "
                    f"{x.get('finding_id', '')} |" for x in sites]
            out.append("")
    return out


def short(sha):
    """Return the abbreviated form of a commit SHA that the ledger prints everywhere."""
    return sha[:9]


def cell(text):
    """Escape a pipe so the text stays in one table cell."""
    return text.replace("|", "\\|")


def main():
    if len(sys.argv) not in (2, 3):
        fail("usage: render-ledger.py <review.json> [<ledger.md>]")
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) == 3 else os.path.join(os.path.dirname(os.path.abspath(src)), "ledger.md")
    with open(src, encoding="utf-8") as fh:
        review = json.load(fh)
    check(review)
    try:
        text = render(review)
    except KeyError as e:
        fail(f"missing field {e}")
    with open(dst, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(dst)


if __name__ == "__main__":
    main()
