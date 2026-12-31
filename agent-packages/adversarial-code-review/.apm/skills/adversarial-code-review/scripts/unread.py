#!/usr/bin/env python3
"""Print, per review axis, the added lines that no coverage file of the axis reports as read.

Usage: unread.py --map <work>/shards/map.md --coverage <work>/axes [--axis <axis>]... [--seam-axes <axis>,...]
       unread.py --map ... --coverage ... --gaps [--plan <work>/shards/PLAN.md] [--max-shards N] [--min-lines N]

The map is what code-map.py printed: per changed code file an `Added:` line of ranges, and a `## Tests` list with the
added ranges of each test file. The coverage directory holds the `*-coverage.md` files the axis subagents wrote, in the
coverage format of references/sharding.md: a `## <axis>` section per axis, each a list of `- <path>: <ranges>`, `all`,
or `none`, where an entry `scanned <ranges> for <what>` (or `scanned all for <what>`) marks lines searched for a pattern
rather than read line by line. Several entries for one file, in one section or in several files, add up. A section
counts for the axis its heading starts with, so every single, grouped, shard, and read-gap file of an axis
counts, whatever its file name. A `## <axis> checklist` section is not coverage. A coverage file whose name starts with
`seams` holds one section per seam, and counts for each of the seam axes: those given by --seam-axes, by default every
axis that has a shard file, `<axis>--<shard>-coverage.md`.

Each axis is measured over the added lines of the code files; the tests axis over those of the test files too. For each
axis given by --axis (by default the axes that read code a function body at a time), the output gives the added, read,
scanned, and unread line counts, then per file the unread ranges and the ranges only scanned. A scanned line is not
counted as read or as unread. An axis that no coverage section names, because its subagent failed or never ran, counts
every added line as unread, and the output says it has no coverage. An entry part is read as one of four forms and
nothing else: `all` or `full`, alone or with words that restate it (`all added lines`); `none` alone;
a list of ranges; or `scanned` with `all` or a list of ranges, which a `for ...` tail may follow to say what the search
looked for. An entry with a part of any other form, such as `all (except 20-30)`, `1-200 for the parser`, or `all; but
not 20-30`, credits no line of its file, since that part may limit the others. Entries that name a file the map does not
list, parts of no known form, and list items of a coverage section that are not entries are counted on stderr.

With --gaps, the output is instead the shards of the read-gap pass, in two kinds. The full kind holds the lines the
--full-axes (correctness, security) left unread or only scanned, in shards of at most --full-size lines (3000); the path
kind holds the lines the --path-axes (performance, reliability) left unread, in shards of at most --path-size lines
(6000), since its reader reads only part of them. Each shard lists per file the lines of each axis it holds. The shards
of a kind have near-equal sizes and follow the order in which --plan first names each file, which is the risk order of
the shard plan; files it does not name come last, by path. Every axis of the two lists counts, whether or not a
coverage file names it, so pass only the axes that run this round. A kind with fewer lines than --min-lines gets
no shard, and the shards past --max-shards, counted full kind first, are listed as not assigned.
"""
import argparse
import collections
import os
import re
import sys

SHARDABLE = ["correctness", "tests", "security", "reliability", "performance", "telemetry", "simplicity",
             "concurrency-lifecycle"]
RANGE = re.compile(r"(\d+)(?:\s*[-–]\s*(\d+))?")
ITEM = re.compile(r"^\s*[-*]\s+\S")
ENTRY = re.compile(r"^\s*[-*]\s+`?([^`:\s][^`:]*?)`?\s*:\s*(.*)$")
HEADING = re.compile(r"^##\s+(.*?)\s*$")
# A part that says the whole file was read: `all`, or `all` with words that restate what `all` means. Any other wording
# after `all`, a note in parentheses included, may name a partial read, such as `all comments` or `all (except 20-30)`.
FULL = re.compile(r"(all|full)(\s+(added|changed))?(\s+(ranges|lines|hunks|code))?(\s+of\s+the\s+file)?[.!]*")
RANGES = re.compile(r"\d+(\s*[-–]\s*\d+)?(\s*,\s*\d+(\s*[-–]\s*\d+)?)*\.?")
AXIS = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
# A part of an entry that names another file: `; internal/x/budget.go: all`.
MORE = re.compile(r"^\s*`?([\w.*/-]+\.[\w]+)`?\s*:\s*(.*)$")


def ranges_to_lines(text):
    """Read `1-90, 140-180` into a set of line numbers, stopping at the first token that is not a range."""
    lines = set()
    for token in re.split(r"[,\s]+", re.sub(r"\s*([-–])\s*", r"\1", text.strip())):
        if not token:
            continue
        m = RANGE.fullmatch(token)
        if not m:
            break
        a = int(m.group(1))
        b = int(m.group(2) or a)
        lines.update(range(min(a, b), max(a, b) + 1))
    return lines


def n_lines(n):
    return f"{n} line" if n == 1 else f"{n} lines"


def fmt(lines):
    return ", ".join(f"{a}-{b}" if a != b else str(a) for a, b in runs(lines))


def read_map(path):
    """Return (code, tests): path -> set of added lines, for code files and for test files."""
    code, tests, current, in_tests = {}, {}, None, False
    for line in open(path, encoding="utf-8"):
        m = re.match(r"^## (.+?) \(\+\d+\)\s*$", line)
        if m:
            current, in_tests = m.group(1), False
            continue
        if line.startswith("## "):
            current, in_tests = None, line.strip() == "## Tests"
            continue
        m = re.match(r"^Added: (.*)$", line)
        if m and current:
            code[current] = set() if m.group(1).startswith("none") else ranges_to_lines(m.group(1))
            continue
        m = re.match(r"^- (.+?) \(\+\d+\), (?:added (.+?)(?::|$)|removes)", line.rstrip("\n"))
        if m and in_tests:
            tests[m.group(1)] = ranges_to_lines(m.group(2) or "")
    return code, tests


def split_entry(paths, spec):
    """Split one list entry into (paths, spec) pairs: `a.go, b.go: all; c.go: 1-90` gives two."""
    out = [([p for p in re.split(r",\s*", paths) if p], [])]
    for part in spec.split(";"):
        m = MORE.match(part)
        if m:
            out.append(([m.group(1)], [m.group(2)]))
        else:
            out[-1][1].append(part)
    return [(names, ";".join(parts)) for names, parts in out]


def resolve(name, files):
    """Match a path as written in a coverage file to a path of the map: exactly, or by a unique trailing part."""
    name = name.strip()
    if name in files:
        return name
    name = name.removeprefix("./")
    if name in files:
        return name
    hits = [f for f in files if f.endswith("/" + name)]
    return hits[0] if len(hits) == 1 else None


def parse_spec(spec, added):
    """Return (read, scanned, unparsed) of one entry: the lines read, the lines only scanned, and the number of parts
    that are none of `all`, `none`, a range list, or `scanned` with `all` or a range list. An entry with such a part
    credits nothing, since the part may limit the others. `added` is the file's added lines, which `all` stands for."""
    read, scanned, unparsed = set(), set(), 0
    for part in re.split(r";(?![^()]*\))", spec):
        part = part.strip().lower().rstrip(".")
        if not part:
            continue
        if part.startswith("scanned"):
            # What follows `for` says what the search looked for; it holds no range of its own.
            part = re.split(r"\s\bfor\b", " " + part[len("scanned"):], maxsplit=1)[0].strip().rstrip(".")
            if FULL.fullmatch(part):
                scanned.update(added)
            elif RANGES.fullmatch(part):
                scanned.update(ranges_to_lines(part) & added if added else ranges_to_lines(part))
            else:
                unparsed += 1
        elif FULL.fullmatch(part):
            read.update(added)
        elif part == "none":
            pass
        elif RANGES.fullmatch(part):
            read.update(ranges_to_lines(part) & added if added else ranges_to_lines(part))
        else:
            unparsed += 1
    if unparsed:
        return set(), set(), unparsed
    return read, scanned, 0


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--map", required=True)
    p.add_argument("--coverage", required=True, help="the directory of *-coverage.md files")
    p.add_argument("--axis", action="append", default=[])
    p.add_argument("--seam-axes", default=None)
    p.add_argument("--gaps", action="store_true", help="print the shards of the read-gap pass instead")
    p.add_argument("--plan", help="shards/PLAN.md, whose order of files the shards follow")
    p.add_argument("--full-axes", default="correctness,security")
    p.add_argument("--path-axes", default="performance,reliability")
    p.add_argument("--full-size", type=int, default=3000)
    p.add_argument("--path-size", type=int, default=6000)
    p.add_argument("--max-shards", type=int, default=None)
    p.add_argument("--min-lines", type=int, default=0)
    args = p.parse_args()

    code, tests = read_map(args.map)
    every = {**code, **tests}
    files = sorted(f for f in os.listdir(args.coverage) if f.endswith("-coverage.md"))
    if args.seam_axes is not None:
        seam_axes = [a.strip() for a in args.seam_axes.split(",") if a.strip()]
    else:
        seam_axes = sorted({f.split("--")[0] for f in files if "--" in f and not f.startswith("seams")})

    read = collections.defaultdict(lambda: collections.defaultdict(set))
    scanned = collections.defaultdict(lambda: collections.defaultdict(set))
    seen_axes, unknown, voided, malformed = set(), collections.Counter(), [], []
    for cov_name in files:
        seams = cov_name.startswith("seams")
        section = None
        for line in open(os.path.join(args.coverage, cov_name), encoding="utf-8"):
            m = HEADING.match(line)
            if m:
                heading = m.group(1).strip().lower()
                section = None if "checklist" in heading else heading
                continue
            if section is None:
                continue
            if not seams and AXIS.match(section):
                seen_axes.add(AXIS.match(section).group(0))
            m = ENTRY.match(line)
            if not m:
                if ITEM.match(line):
                    malformed.append(f"{cov_name}: {line.strip()}")
                continue
            if seams:
                axes = seam_axes
            else:
                axes = [AXIS.match(section).group(0)] if AXIS.match(section) else []
            for names, spec in split_entry(m.group(1), m.group(2)):
                for name in names:
                    path = resolve(name, every)
                    if path is None:
                        if re.fullmatch(r"[\w.-]+(?:/[\w.-]+)+|[\w-]+\.\w+", name.strip()):
                            unknown[name.strip()] += 1
                        continue
                    r, s, bad = parse_spec(spec, every[path])
                    if bad:
                        voided.append(f"{cov_name}: {path}: {spec.strip()}")
                    for axis in axes:
                        seen_axes.add(axis)
                        read[axis][path] |= r
                        scanned[axis][path] |= s

    if unknown:
        print(f"unread: {sum(unknown.values())} entries name a file that is not a code or test file of the map, "
              f"such as {', '.join(sorted(unknown)[:5])}", file=sys.stderr)
    if voided:
        print(f"unread: {len(voided)} coverage entries have a part that is not `all`, `none`, a range list, or "
              f"`scanned` with `all` or a range list, and credit no line; such as:", file=sys.stderr)
        for entry in voided[:5]:
            print(f"  {entry}", file=sys.stderr)

    if malformed:
        print(f"unread: {len(malformed)} list items of a coverage section are not `- <path>: <ranges>` entries and "
              f"credit no line; such as:", file=sys.stderr)
        for entry in malformed[:5]:
            print(f"  {entry}", file=sys.stderr)

    def measure(axis):
        """Return, per file of the axis's scope, the (read, scanned only, unread) added lines."""
        scope = every if axis == "tests" else code
        out = {}
        for path in sorted(scope):
            added = scope[path]
            r = added & read[axis][path]
            s = (added & scanned[axis][path]) - r
            out[path] = (r, s, added - r - s)
        return out

    if args.gaps:
        gaps(args, measure)
        return

    axes = args.axis or SHARDABLE
    print("# Unread added lines\n")
    print("| Axis | Added | Read | Scanned only | Unread |")
    print("| --- | ---: | ---: | ---: | ---: |")
    details = []
    for axis in axes:
        files_of = measure(axis)
        total = sum(len(r) + len(s) + len(u) for r, s, u in files_of.values())
        n_read = sum(len(r) for r, _, _ in files_of.values())
        n_scanned = sum(len(s) for _, s, _ in files_of.values())
        lines = []
        for path, (r, s, u) in files_of.items():
            if u or s:
                parts = [f"unread {fmt(u)}"] if u else []
                parts += [f"scanned {fmt(s)}"] if s else []
                lines.append(f"- {path} ({len(u)} unread): {'; '.join(parts)}")
        unread = total - n_read - n_scanned
        share = f" ({100 * unread / total:.0f}%)" if total else ""
        missing = axis not in seen_axes
        print(f"| {axis} | {total} | {n_read} | {n_scanned} | {unread}{share}{' (no coverage)' if missing else ''} |")
        if missing:
            lines.insert(0, "No coverage section names this axis; every added line counts as unread.")
        elif not total:
            lines.append("The change adds no line this axis reads.")
        elif not lines:
            lines.append("Every added line was read.")
        details.append((axis, lines))
    for axis, lines in details:
        print(f"\n## {axis}\n")
        print("\n".join(lines))


def runs(lines):
    out, run = [], None
    for n in sorted(lines):
        if run and n == run[1] + 1:
            run[1] = n
        else:
            if run:
                out.append(tuple(run))
            run = [n, n]
    if run:
        out.append(tuple(run))
    return out


def entries(current, per_file):
    """List a shard's files, each with the lines of each axis that falls in the shard."""
    return [(path, {a: l & lines for a, l in per_file[path].items() if l & lines}) for path, lines in current.items()]


def gaps(args, measure):
    """Print the shards of the read-gap pass: the full kind first, then the path kind, in the order of the plan."""
    order_text = open(args.plan, encoding="utf-8").read() if args.plan else ""

    def rank(path):
        # The whole path, not the end of a longer one or the start of another file's name.
        m = re.search(rf"(?<![\w/.-])(?:\./)?{re.escape(path)}(?![\w/-]|\.\w)", order_text)
        return (m.start() if m else len(order_text) + 1, path)

    kinds = [("full", [a for a in args.full_axes.split(",") if a], True, args.full_size),
             ("path", [a for a in args.path_axes.split(",") if a], False, args.path_size)]
    shards, left = [], []
    for kind, axes, with_scanned, size in kinds:
        per_file = collections.defaultdict(dict)
        for axis in axes:
            for path, (_, s, u) in measure(axis).items():
                lines = u | s if with_scanned else u
                if lines:
                    per_file[path][axis] = lines
        total = sum(len(set().union(*v.values())) for v in per_file.values())
        if not total:
            continue
        if total < args.min_lines:
            left.append(f"{kind} kind ({', '.join(axes)}): {n_lines(total)}, under the minimum of {args.min_lines}")
            continue
        # As many shards as the size needs, of near-equal size, cut in the order of the plan.
        count = -(-total // size)
        cut = -(-total // count)
        current, n = collections.defaultdict(set), 0
        for path in sorted(per_file, key=rank):
            for line in sorted(set().union(*per_file[path].values())):
                current[path].add(line)
                n += 1
                if n == cut:
                    shards.append((kind, entries(current, per_file), n))
                    current, n = collections.defaultdict(set), 0
        if n:
            shards.append((kind, entries(current, per_file), n))
    if args.max_shards is not None and len(shards) > args.max_shards:
        for kind, held, n in shards[args.max_shards:]:
            left.append(f"{kind} kind: {n_lines(n)} in {', '.join(sorted({p for p, _ in held}))}")
        shards = shards[:args.max_shards]

    print("# Read-gap shards\n")
    for i, (kind, held, n) in enumerate(shards, 1):
        axes = sorted({a for _, by_axis in held for a in by_axis})
        print(f"## gap-{i} ({kind}: {', '.join(axes)})\n")
        for path, by_axis in held:
            print(f"- {path}: " + "; ".join(f"{a} {fmt(l)}" for a, l in sorted(by_axis.items())))
        print(f"\nTotal: {n_lines(n)}.\n")
    if not shards and left:
        print("No shards: every line the pass left unread is listed under Not assigned.\n")
    elif not shards:
        print("No shards: no axis of the pass left a line unread.\n")
    if left:
        print("## Not assigned\n")
        print("\n".join(f"- {x}" for x in left))


if __name__ == "__main__":
    main()
