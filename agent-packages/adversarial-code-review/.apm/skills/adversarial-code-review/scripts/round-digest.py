#!/usr/bin/env python3
"""Print what happened to a request since the earlier round of its review: commits, threads, and the earlier findings.

Usage:
  round-digest.py --fetch-github <owner>/<repo>#<number> > notes.json
  round-digest.py --previous <review.json> --notes <notes.json> --base <sha> [--head <sha>] [--repo <repo>]

The first form writes the request's published discussion as a JSON array of notes, leaving out a pending review. Each
note has `thread` (the id of its discussion, or null for a review body or a conversation comment), `url`, `author`,
`created_at` (ISO 8601), `body`, `commit` (the head the note was written at, or null), `resolved`, and `outdated`
(null where the platform does not say). A platform other than GitHub gets the same array from its own API, with `url`
in the form adversarial-code-review records in a finding's `prior_thread`, since the two are compared as strings,
ignoring letter case.

The second form reads the earlier round's review.json and the notes, and prints a Markdown digest. <repo> is a checkout
that holds both heads, the current directory by default, and <head> defaults to its HEAD. A note with no `commit` is
placed at the head its `Reviewed at` line names, as review-delivery ends a general comment. A finding counts as sent
where a line of a note placed at the earlier head opens with its tag, `**<id> <severity>`, as review-delivery writes it,
in the first note of a thread or in a note outside any thread; or where its `prior_thread` is the URL of a note in a
thread, since review-delivery posts such a finding as a reply in that thread. A finding whose tag opens a line of such a
note placed at another head is listed apart, unless it counts as sent. The severity shown is the one in review.json,
with the one the tag carried where the two differ. Where the checkout lacks the earlier head, the digest says so and
lists the findings without the commits and files changed since.
"""
import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone

FINDING_TAG = re.compile(r"^\*\*(F\d+) (major|minor|nit)\b", re.M)
REVIEWED_AT = re.compile(r"^Reviewed at \[?`?([0-9a-fA-F]{7,40})\b", re.M)
CODE = re.compile(r"^```.*?^```[^\n]*$|`[^`\n]*`", re.M | re.S)
MENTION = re.compile(r"(?<![\w/])@([A-Za-z0-9][A-Za-z0-9-]*)")


def run(*args):
    """Return the output of a command, or exit naming the command and quoting its error where it fails."""
    result = subprocess.run(args, capture_output=True, text=True)
    if result.returncode:
        # A GraphQL query is long and adds nothing to the error; its first words name the call.
        command = " ".join(a if len(a) <= 60 else a[:40] + "..." for a in args)
        sys.exit(f"round-digest: {command} exited with {result.returncode}: {result.stderr.strip()}")
    return result.stdout


def git(repo, *args):
    return run("git", "-C", repo, *args)


def has_commit(repo, sha):
    return subprocess.run(["git", "-C", repo, "cat-file", "-e", f"{sha}^{{commit}}"],
                          capture_output=True).returncode == 0


def same_commit(a, b):
    """Compare two SHAs, either of which may be abbreviated."""
    if not a or not b:
        return False
    n = min(len(a), len(b))
    return n >= 7 and a[:n].lower() == b[:n].lower()


COMMENT_FIELDS = "url author{login} createdAt body originalCommit{oid} pullRequestReview{state}"
THREADS_QUERY = """query($owner:String!,$name:String!,$number:Int!,$cursor:String){
repository(owner:$owner,name:$name){pullRequest(number:$number){
reviewThreads(first:50,after:$cursor){pageInfo{hasNextPage endCursor}
nodes{id isResolved isOutdated comments(first:100){pageInfo{hasNextPage endCursor} nodes{FIELDS}}}}}}}
""".replace("FIELDS", COMMENT_FIELDS)
COMMENTS_QUERY = """query($id:ID!,$cursor:String){node(id:$id){... on PullRequestReviewThread{
comments(first:100,after:$cursor){pageInfo{hasNextPage endCursor} nodes{FIELDS}}}}}
""".replace("FIELDS", COMMENT_FIELDS)


def graphql(query, **variables):
    args = ["gh", "api", "graphql", "-f", f"query={query}"]
    for key, value in variables.items():
        if value is not None:
            args += ["-F" if isinstance(value, int) else "-f", f"{key}={value}"]
    return json.loads(run(*args))["data"]


def thread_comments(thread):
    """Return every comment of a review thread, paging past the ones the thread query returned."""
    comments = thread["comments"]
    nodes = list(comments["nodes"])
    while comments["pageInfo"]["hasNextPage"]:
        page = graphql(COMMENTS_QUERY, id=thread["id"], cursor=comments["pageInfo"]["endCursor"])
        comments = page["node"]["comments"]
        nodes += comments["nodes"]
    return nodes


def fetch_github(target):
    """Return the published notes of a GitHub pull request named as <owner>/<repo>#<number>, read through gh."""
    m = re.fullmatch(r"([^/\s]+)/([^#\s]+)#(\d+)", target)
    if not m:
        sys.exit(f"round-digest: expected <owner>/<repo>#<number>, got {target!r}")
    owner, name, number = m.group(1), m.group(2), int(m.group(3))
    notes = []
    cursor = None
    while True:
        threads = graphql(THREADS_QUERY, owner=owner, name=name, number=number,
                          cursor=cursor)["repository"]["pullRequest"]["reviewThreads"]
        for t in threads["nodes"]:
            for c in thread_comments(t):
                if (c["pullRequestReview"] or {}).get("state") == "PENDING":
                    continue
                notes.append({"thread": t["id"], "url": c["url"], "author": (c["author"] or {}).get("login"),
                              "created_at": c["createdAt"], "body": c["body"],
                              "commit": (c["originalCommit"] or {}).get("oid"), "resolved": t["isResolved"],
                              "outdated": t["isOutdated"]})
        if not threads["pageInfo"]["hasNextPage"]:
            break
        cursor = threads["pageInfo"]["endCursor"]
    pages = json.loads(run("gh", "api", "--paginate", "--slurp", f"repos/{owner}/{name}/pulls/{number}/reviews"))
    for r in (r for page in pages for r in page):
        if r["body"] and r["state"] != "PENDING":
            notes.append({"thread": None, "url": r["html_url"], "author": (r["user"] or {}).get("login"),
                          "created_at": r["submitted_at"], "body": r["body"], "commit": r["commit_id"],
                          "resolved": None, "outdated": None})
    pages = json.loads(run("gh", "api", "--paginate", "--slurp", f"repos/{owner}/{name}/issues/{number}/comments"))
    for c in (c for page in pages for c in page):
        notes.append({"thread": None, "url": c["html_url"], "author": (c["user"] or {}).get("login"),
                      "created_at": c["created_at"], "body": c["body"], "commit": None, "resolved": None,
                      "outdated": None})
    notes.sort(key=lambda n: n["created_at"])
    return notes


def placed_at(note):
    """Return the head a note was written at: its commit, or else the SHA its `Reviewed at` line names."""
    if note["commit"]:
        return note["commit"]
    m = REVIEWED_AT.search(note["body"] or "")
    return m.group(1) if m else None


def tags(note):
    """Map each finding id whose tag opens a line of the note, outside code blocks and code spans, to its severity."""
    return dict(reversed(FINDING_TAG.findall(CODE.sub("", note["body"] or ""))))


def thread_state(root):
    state = "resolved" if root["resolved"] else "open" if root["resolved"] is False else "state unknown"
    return state + (", outdated" if root["outdated"] else "")


def replies(later, author):
    """Summarize the notes in later that answer a finding author sent.

    A note by author itself counts unless it opens with a finding tag, since one account may both publish the review
    and answer it.
    """
    others = [n for n in later if (n["author"] or "").casefold() != (author or "").casefold() or not tags(n)]
    if not others:
        return "none"
    last = others[-1]
    return f"{len(others)}, last by {last['author']} on {last['created_at'][:10]} ({last['url']})"


def n_commits(n):
    return f"{n} commit" if n == 1 else f"{n} commits"


def table_row(*cells):
    """Return a Markdown table row, with an empty cell written as one space."""
    return "|" + "|".join(f" {c} " if c else " " for c in cells) + "|"


def citing(notes, note, fid):
    """Return the notes after note whose text names fid."""
    return [n for n in notes if n["created_at"] > note["created_at"] and re.search(rf"\b{fid}\b", n["body"] or "")]


def where(note, notes, threads, fid):
    """Return the Sent, State, and Replies cells of a finding the note carried."""
    if note["thread"]:
        ns = threads[note["thread"]]
        return f"[thread]({note['url']})", thread_state(ns[0]), replies(ns[ns.index(note) + 1:], note["author"])
    return f"[body]({note['url']})", "", replies(citing(notes, note, fid), note["author"])


def history(repo, prev_base, prev_head, base, head):
    """Return the digest lines on the commits since prev_head, and the set of paths changed since."""
    out = []
    ancestor = subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", prev_head, head]).returncode == 0
    if ancestor:
        out += [f"{prev_head[:8]} is an ancestor of the head {head[:8]}: the change since is "
                f"`git diff {prev_head[:8]} {head[:8]}`.", ""]
        log = git(repo, "log", "--reverse", "--format=%h %s", f"{prev_head}..{head}", f"^{base}")
        since = f"{prev_head}..{head}"
        merged = int(git(repo, "rev-list", "--count", since)) - int(git(repo, "rev-list", "--count", since, f"^{base}"))
        if merged:
            out += [f"The branch also took {n_commits(merged)} from its base, which the list below leaves out; the "
                    f"diff and the files changed since include what they changed.", ""]
    else:
        out += [f"{prev_head[:8]} is not an ancestor of the head {head[:8]}: the branch was rewritten. Compare the "
                f"commits with `git range-diff {prev_base[:8]}..{prev_head[:8]} {base[:8]}..{head[:8]}`, which leaves "
                f"out merge commits, and the trees with `git diff {prev_head[:8]} {head[:8]}`, which also holds what "
                f"the base gained.", ""]
        log = git(repo, "log", "--reverse", "--format=%h %s", f"{base}..{head}")
    out += ["## Commits since" if ancestor else "## Commits of the rewritten branch", ""]
    out += [f"- {line}" for line in log.splitlines()] or ["- none"]
    # Without renames, a renamed file is listed under its old path and its new one, as a finding may name either.
    # -z keeps a name git would otherwise quote, such as one with a non-ASCII letter, as the finding spells it.
    changed = set(git(repo, "diff", "--name-only", "-z", "--no-renames", prev_head, head).split("\0")) - {""}
    out += ["", f"Files changed since: {len(changed)}.", ""]
    return out, changed


def digest(previous, notes, repo, base, head):
    prev_head = previous["revision"]["head"]
    out = [f"# Since the earlier round at {prev_head[:8]}", ""]
    present = has_commit(repo, prev_head)
    if present:
        lines, changed = history(repo, previous["revision"]["base"], prev_head, base, head)
        out += lines
    else:
        out += [f"The checkout does not hold {prev_head}, so the commits and files changed since are not listed. "
                f"Fetch it and run again; where the platform no longer has it, use the tables as they are.", ""]

    threads = {}
    for n in notes:
        if n["thread"]:
            threads.setdefault(n["thread"], []).append(n)
    # The host, the owner, and the repository name of a URL may be spelled in any letter case.
    thread_of_url = {n["url"].casefold(): n["thread"] for n in notes if n["thread"] and n["url"]}
    roots = [ns[0] for ns in threads.values()] + [n for n in notes if not n["thread"]]
    sent = {}  # finding id -> the note the author last saw it in
    older = []  # (id, note) for a note placed at another head that opens with the finding's tag
    for root in roots:
        for fid in tags(root):
            if same_commit(placed_at(root), prev_head):
                sent.setdefault(fid, root)
            else:
                older.append((fid, root))
    for f in previous["findings"]:
        thread = thread_of_url.get((f.get("prior_thread") or "").casefold())
        if f["id"] in sent or not thread:
            continue
        tagged = [n for n in threads[thread] if f["id"] in tags(n)]
        sent[f["id"]] = tagged[-1] if tagged else threads[thread][0]
    # The earlier round started with the first note it wrote; a thread root it only continued is older than that.
    # With nothing sent, the commit time of the earlier head stands in for the start of the round, and without that
    # commit every note counts.
    round_start = min((n["created_at"] for fid, n in sent.items() if fid in tags(n)), default=None)
    if round_start is None:
        round_start = datetime.fromtimestamp(int(git(repo, "log", "-1", "--format=%ct", prev_head)),
                                             timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if present else ""

    out += ["## Findings of the earlier round", "",
            "| Finding | Severity | Gate | Sent | State | Replies since | File changed since |",
            "| --- | --- | --- | --- | --- | --- | --- |"]
    older = [(fid, root) for fid, root in older if fid not in sent]
    for f in previous["findings"]:
        fid, path = f["id"], (f.get("location") or {}).get("path")
        file_changed = "no file" if not path else "unknown" if not present else "yes" if path in changed else "no"
        severity, note = f["severity"], sent.get(fid)
        tagged = note and tags(note).get(fid)
        if tagged and tagged != severity:
            severity += f", sent as {tagged}"
        if not note:
            elsewhere = ", the id was sent at another head" if any(fid == o for o, _ in older) else ""
            cells = (f"no{elsewhere}", "", "")
        else:
            cells = where(note, notes, threads, fid)
        out.append(table_row(fid, severity, f.get("gate") or "none", *cells, file_changed))

    if older:
        out += ["", "## Findings sent at other heads", "",
                "| Finding | Head | Sent | State | Replies |", "| --- | --- | --- | --- | --- |"]
        for fid, root in older:
            out.append(table_row(fid, (placed_at(root) or "?")[:8], *where(root, notes, threads, fid)))

    open_mentions = []
    for i, n in enumerate(notes):
        if n["created_at"] < round_start:
            continue
        author = (n["author"] or "").casefold()
        for login in dict.fromkeys(MENTION.findall(CODE.sub("", n["body"] or ""))):
            if login.casefold() != author and not any((m["author"] or "").casefold() == login.casefold()
                                                     for m in notes[i + 1:]):
                open_mentions.append((login, n))
    out += ["", "## Mentions with no later note by the person mentioned", ""]
    out += [f"- @{login}, by {n['author']} on {n['created_at'][:10]}: {n['url']}" for login, n in open_mentions] \
        or ["- none"]
    return "\n".join(out) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--fetch-github", metavar="OWNER/REPO#N")
    p.add_argument("--previous")
    p.add_argument("--notes")
    p.add_argument("--base")
    p.add_argument("--head", default="HEAD")
    p.add_argument("--repo", default=".")
    a = p.parse_args()
    if a.fetch_github:
        json.dump(fetch_github(a.fetch_github), sys.stdout, ensure_ascii=False, indent=1)
        return
    if not (a.previous and a.notes and a.base):
        p.error("--previous, --notes, and --base are required without --fetch-github")
    with open(a.previous, encoding="utf-8") as fh:
        previous = json.load(fh)
    with open(a.notes, encoding="utf-8") as fh:
        notes = sorted(json.load(fh), key=lambda n: n["created_at"])
    head = git(a.repo, "rev-parse", a.head).strip()
    sys.stdout.write(digest(previous, notes, a.repo, a.base, head))


if __name__ == "__main__":
    main()
