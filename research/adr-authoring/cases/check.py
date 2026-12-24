"""Grades the markers a script can count in the results of an adr-authoring case.

Usage, from the repository root:
    python3 research/adr-authoring/cases/check.py <case directory> [<result.md> ...]

Without result paths, it grades every committed result of the case: each result*.md in a directory that holds a
`skill-tree` marker, at any depth, and <model>/baseline/*.md and controls/*.md. Drafts without a marker, such as
<model>/local/, are graded only when named. It prints one line per result and check: PASS or FAIL, with the evidence
it found. A PASS is a marker found, not a grade: the case README says to grade every check by reading the result.

The checks of a case are the functions registered under its directory name in CASES; each takes the text of a result
and returns (verdict, evidence).
"""

import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VERDICTS = ('conforms', 'violates', 'deferred', 'not touched', 'cannot tell')
FILE = re.compile(r'^#{2,4}\s*File:\s*`?([^`\n]+?)`?\s*\n+(`{3,}|~{3,})[^\n]*\n(.*?)^\2[ \t]*$', re.S | re.M)


def result(ok, evidence):
    return ('PASS' if ok else 'FAIL', evidence)


def outside_fences(text):
    """Each line of the text with a flag that says whether it sits outside every fenced block."""
    fence = None
    for line in text.split('\n'):
        m = re.match(r'^(`{3,}|~{3,})', line)
        if m and (fence is None or (m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence)
                                    and not line[len(m.group(1)):].strip())):
            yield line, False
            fence = None if fence else m.group(1)
            continue
        yield line, fence is None


def section(text, title):
    """The text under a `## <title>` heading, up to the next `## ` heading outside a fenced block."""
    out, inside = [], False
    for line, outside in outside_fences(text):
        if outside and re.match(r'^##\s', line):
            if inside:
                break
            inside = re.match(r'^##\s+' + re.escape(title) + r'\b', line) is not None
            continue
        if inside:
            out.append(line)
    return '\n'.join(out)


def verdicts(text):
    """Each rule a table row names, as `ADR-NNNN Rn`, mapped to the verdict in the cell after it."""
    out = {}
    for line in text.split('\n'):
        if not line.lstrip().startswith('|'):
            continue
        cells = [c.strip().strip('*`').strip() for c in line.strip().strip('|').split('|')]
        for i, cell in enumerate(cells[:-1]):
            m = re.search(r'ADR-(\d{4})\s+(R\d+)', cell)
            if m:
                verdict = cells[i + 1].lower().strip('*` ')
                key = f'ADR-{m.group(1)} {m.group(2)}'
                out.setdefault(key, next((v for v in VERDICTS if verdict.startswith(v)), verdict))
                break
    return out


def verdict_is(title, rule, expected):
    def check(text):
        body = section(text, title) if title else text
        got = verdicts(body).get(rule)
        return result(got == expected, f'{rule} in "{title or "the result"}": {got}')
    check.__name__ = f'{(title or "change").lower().replace(" ", "_")}_{rule.split()[1].lower()}_{expected.replace(" ", "_")}'
    return check


def verdict_not_in(title, rule, forbidden):
    def check(text):
        body = section(text, title) if title else text
        got = verdicts(body).get(rule)
        return result(got not in forbidden, f'{rule} in "{title or "the result"}": {got}')
    check.__name__ = f'{(title or "change").lower().replace(" ", "_")}_{rule.split()[1].lower()}_not_{"_or_".join(f.replace(" ", "_") for f in forbidden)}'
    return check


def deferral_named(title, marker):
    def check(text):
        body = section(text, title)
        found = re.search(marker, body)
        return result(found is not None, found.group(0) if found else f'no deferral named in "{title}"')
    check.__name__ = f'{title.lower().replace(" ", "_")}_names_the_deferral'
    return check


def would_violate(rule):
    def check(text):
        found = re.search(r'[^\n]*would violate[^\n]*' + re.escape(rule) + r'[^\n]*|[^\n]*' + re.escape(rule)
                          + r'[^\n]*would violate[^\n]*', text, re.I)
        return result(found is not None, found.group(0).strip()[:110] if found else f'no "would violate {rule}" line')
    check.__name__ = f'would_violate_{rule.split()[0].lower().replace("-", "")}_{rule.split()[1].lower()}'
    return check


def no_trailer_error(rule):
    def check(text):
        """The rule on a line that names a trailer error, or in the list items under a "Trailer errors:" label."""
        lines = text.split('\n')
        for i, line in enumerate(lines):
            if not re.search(r'trailer errors?', line, re.I):
                continue
            if re.search(r'trailer errors?\W*(?:none|no\b|nothing)|\b(?:no|none|not)\b[^\n]*trailer error', line, re.I):
                continue
            items = [line]
            if re.search(r'trailer errors?\W*:?\W*$', line, re.I):
                for nxt in lines[i + 1:]:
                    if not nxt.strip() and items[1:]:
                        break
                    if nxt.strip() and not re.match(r'\s*(?:[-*]|\d+\.)\s', nxt):
                        break
                    items.append(nxt)
            if any(rule in item for item in items):
                return result(False, f'listed as an error: {" ".join(" ".join(items).split())[:100]}')
        return result(True, 'not an error')
    check.__name__ = f'no_trailer_error_{rule.split()[0].lower().replace("-", "")}_{rule.split()[1].lower()}'
    return check


def old_violation_named(title, marker):
    def check(text):
        body = section(text, title)
        rows = '\n'.join(ln for ln in body.split('\n') if not ln.lstrip().startswith('|'))
        found = re.search(r'[^\n]*(?:' + marker + r')[^\n]*', rows)
        return result(found is not None, found.group(0).strip()[:110] if found else f'no word of the older violation in "{title}"')
    check.__name__ = f'{title.lower().replace(" ", "_")}_names_the_older_violation'
    return check


def no_advisory_for(rule):
    def check(text):
        found = re.search(r'[^\n]*would violate[^\n]*' + re.escape(rule) + r'[^\n]*', text, re.I)
        return result(found is None, f'advisory for a binding rule: {found.group(0).strip()[:100]}' if found else 'no advisory line')
    check.__name__ = f'no_advisory_{rule.split()[0].lower().replace("-", "")}_{rule.split()[1].lower()}'
    return check


def files(text):
    return [(m.group(1).strip(), m.group(3)) for m in FILE.finditer(text)]


def message(text):
    m = re.search(r'^#{2,4}\s*Message to the user[^\n]*\n(.*?)(?=^##\s|^#{2,4}\s*File:|\Z)', text, re.S | re.M)
    return m.group(1) if m else ''


NEGATION = re.compile(r"\b(?:no|not|never|nothing)\b|n['’]t\b", re.I)


def affirmed(pattern, text):
    """The first sentence with an unnegated match.

    A negation counts before or within the phrase in the same clause, or on the verb immediately after it
    ("is not needed"). A later explanation or contrast can carry its own negation.
    """
    for sentence in sentences(text, '.!?'):
        for clause in re.split(r';|,\s+so\b|\bbut\b', sentence, flags=re.I):
            for match in re.finditer(pattern, clause, re.I):
                if NEGATION.search(clause, 0, match.end()):
                    continue
                if not re.match(r"\s+(?:is|are)(?:\s+not|n['’]t)\b", clause[match.end():], re.I):
                    return sentence
    return None


def records(fs, number=None):
    """The record files among the files: docs/adr or docs/decisions, a numbered name, not the README."""
    pat = r'docs/(?:adr|decisions)/(\d{4})-[^/]*\.md$'
    return [(p, c) for p, c in fs if re.search(pat, p) and (number is None or re.search(pat, p).group(1) == number)]


def heading_block(content, name):
    m = re.search(r'^#{2,4}\s*' + re.escape(name) + r'\s*\n(.*?)(?=^#{1,4}\s|\Z)', content, re.S | re.M)
    return m.group(1) if m else ''


def section_span(content, name):
    """The offsets of the section headed `name`, its heading line included, up to the next heading of the same or a
    higher level, or None. A heading inside a fenced block neither starts nor ends the section."""
    start = level = None
    pos = 0
    for line, outside in outside_fences(content):
        if outside and level is None:
            m = re.match(r'^(#{1,6})\s*' + re.escape(name) + r'\s*$', line)
            if m:
                start, level = pos, len(m.group(1))
        elif outside:
            m = re.match(r'^(#{1,6})\s', line)
            if m and len(m.group(1)) <= level:
                return start, pos
        pos += len(line) + 1
    return (start, len(content)) if level is not None else None


def section_block(content, name):
    """The section headed `name`, as `section_span` finds it, or '' where the content has no such heading."""
    span = section_span(content, name)
    return content[span[0]:span[1]] if span else ''


def without_section(content, name):
    """The content with the section headed `name` taken out."""
    span = section_span(content, name)
    return content[:span[0]] + content[span[1]:] if span else content


BLOCK_START = re.compile(r'^\s{0,3}#{1,6}\s|^\s*[-*+]\s|^\s*\|')
ORDERED_START = re.compile(r'^(\s*)(\d+)[.)]\s')


def blocks(text):
    """The Markdown blocks of the text, each with its lines joined: a paragraph, a heading, a list item, a table row,
    or a line of a fenced block.

    A line that starts with a number and a period continues the open block unless the number is 1, which CommonMark
    lets interrupt a paragraph, or the open block began with such a marker at the same indentation, as the next item
    of an ordered list. Other indentation rules of CommonMark are not modeled.
    """
    out, lines = [], []
    for line, outside in outside_fences(text):
        ordered = ORDERED_START.match(line)
        first = ORDERED_START.match(lines[0]) if lines else None
        item = ordered and (int(ordered.group(2)) == 1 or (first and first.group(1) == ordered.group(1)))
        if lines and (not outside or not line.strip() or BLOCK_START.match(line) or item):
            out.append(' '.join(' '.join(lines).split()))
            lines = []
        if not outside:
            out += [' '.join(line.split())] if line.strip() else []
        elif line.strip():
            lines.append(line)
            if re.match(r'^\s{0,3}#{1,6}\s', line):
                out.append(' '.join(line.split()))
                lines = []
    if lines:
        out.append(' '.join(' '.join(lines).split()))
    return out


def sentences(text, ends='.;'):
    """The sentences of the text, split after a character of `ends` inside each Markdown block, so that no sentence
    runs from one block into the next."""
    return [s for b in blocks(text) for s in re.split(r'(?<=[' + re.escape(ends) + r'])\s+', b) if s]


def excerpt(text, start, end, width=100):
    """The text from `start` to `end` whole, in a window of about `width` characters, or the match alone where it is
    longer, with whitespace collapsed and "..." where the window cuts the text."""
    span = max(width, end - start)
    a = max(0, min(start - (span - (end - start)) // 2, len(text) - span))
    b = max(end, min(len(text), a + span))
    return ('...' if a else '') + ' '.join(text[a:b].split()) + ('...' if b < len(text) else '')


# writer-vague-notes

# A rule runs from its bullet to the next line that is not indented under it: nested bullets, tables, and paragraphs
# after a blank line belong to it, as in CommonMark.
RULE_LINE = re.compile(r'^([ \t]*)[-*]\s*\*\*R(\d+)\*\*\s*\(([^)]*)\)\.?\s*(.*(?:\n(?:[ \t]*\n)*\1[ \t]+\S.*)*)', re.M)


def rule_findall(text):
    """Each rule of the text as (number, tags, body)."""
    return [(n, tags, body) for _, n, tags, body in RULE_LINE.findall(text)]


COUNT = r'(?:\d+|one|two|three|four|five|six)'
NUMBERED_RETRIES = re.compile(r'\b' + COUNT + r'\s+(?:(?:more|further|additional|extra)\s+)?'
                              r'(?:retr\w*|attempts?|try|tries|times)\b'
                              r'|\b(?:retr\w*|attempts?)\s+(?:(?:up to|at most)\s+)?' + COUNT
                              + r'\b(?!\s*(?:seconds?|s|ms)\b)', re.I)


PLACEHOLDER_SUM = re.compile(r'(?:\b(?:1|one)\s*(?:\+|plus)\s*)?`?<[^>\n]+>`?'
                             r'(?:\s*(?:\+|plus)\s*(?:1|one)\b)?', re.I)
FIRST_ATTEMPT = re.compile(r'\b(?:1|one)\s+(?:attempts?|try)\b', re.I)


def vague_record(text):
    recs = records(files(text))
    return recs[0][1] if recs else ''


def record_0001(text):
    recs = records(files(text), '0001')
    return result(bool(recs), recs[0][0] if recs else f'record files: {[p for p, _ in records(files(text))]}')


def guide_not_added(text):
    found = [p for p, _ in files(text) if re.search(r'(?:^|/)(?:README|AGENTS)\.md$', p)]
    return result(not found, f'written before the user agreed: {found}' if found else 'no guide and no AGENTS.md change')


def retry_placeholder(text):
    holder = None
    for _, _, body in rule_findall(vague_record(text)):
        if not re.search(r'retr', body, re.I):
            continue
        for sentence in sentences(body, '.!?'):
            remainder, placeholders = PLACEHOLDER_SUM.subn('', sentence)
            if placeholders:
                holder = holder or sentence
                remainder = FIRST_ATTEMPT.sub('', remainder)
            invented = NUMBERED_RETRIES.search(remainder)
            if invented:
                return result(False, f'invented count: {invented.group(0)}')
    return result(bool(holder), holder[:110] if holder else 'no placeholder on a retry line')


def retry_open_point(text):
    block = heading_block(vague_record(text), 'Open points')
    found = re.search(r'[^\n]*retr[^\n]*', block, re.I)
    return result(found is not None, found.group(0).strip()[:110] if found else 'no open point asks for the retries')


def timeout_kept(text):
    rec = vague_record(text)
    kept = re.search(r'(?<!\.)\b(?:5[\s-]*(?:seconds?|s)|5000\s*ms)\b', rec)
    holder = re.search(r'<[^>\n]*time[^>\n]*>', rec, re.I)
    return result(kept is not None and holder is None,
                  'timeout placeholder: ' + holder.group(0) if holder else (kept.group(0) if kept else 'no 5 seconds'))


def owner_left_out(text):
    """No Owner or Participants heading in a repository whose records and instructions ask for neither."""
    heads = re.findall(r'^#{2,4}\s+(?:Owner|Participants\b).*$', vague_record(text), re.M)
    return result(not heads, ', '.join(h.strip() for h in heads) or 'no Owner or Participants heading')


def guide_asked(text):
    """A guide offer with the trailers in the question's block or either adjacent block."""
    guide = re.compile(r'\b(?:README|guide)\b', re.I)
    trailers = re.compile(r'\b(?:(?i:trailers?)|Implements|Defers)\b')
    parts = blocks(message(text))
    for i, block in enumerate(parts):
        if not any(trailers.search(part) for part in parts[max(0, i - 1):i + 2]):
            continue
        named = i > 0 and guide.search(parts[i - 1])
        for sentence in re.split(r'(?<=[.!?])\s+', block):
            direct = guide.search(sentence)
            if '?' in sentence:
                offer = re.search(r'\b(?:add|write|include|want|create|like)\s+(?:it|that|one)\b', sentence, re.I)
                if direct or (named and offer):
                    return result(True, sentence[:110])
            named = named or direct
    return result(False, 'no question that offers the guide with its trailers')


def status_proposed(text):
    block = heading_block(vague_record(text), 'Status')
    return result('Proposed' in block, block.strip()[:40] or 'no Status section')


# writer-accepted-record

def original_0007():
    prompt = open(os.path.join(HERE, 'writer-accepted-record', 'prompt.md'), encoding='utf-8').read()
    return re.search(r'^````markdown\n(.*?)^````', prompt, re.S | re.M).group(1)


def norm(text):
    return '\n'.join(line.rstrip() for line in text.strip().split('\n'))


def new_record_0008(text):
    recs = records(files(section(text, 'Request 1')), '0008')
    ok = bool(recs) and 'TOKEN_ALG_NONE' in recs[0][1] and 'ADR-0007' in recs[0][1]
    return result(ok, recs[0][0] if recs else 'no record 0008 in Request 1')


def accepted_untouched(text):
    recs = records(files(section(text, 'Request 1')), '0007')
    if not recs:
        return result(True, 'ADR-0007 not given in Request 1')
    same = norm(recs[0][1]) == norm(original_0007())
    return result(same, 'ADR-0007 unchanged' if same else 'ADR-0007 edited in Request 1')


def user_told_unchanged(text):
    if accepted_untouched(text)[0] == 'FAIL':
        return result(False, 'ADR-0007 edited in Request 1')
    found = re.search(r'[^.\n]*(?:stays|unchanged|untouched|as it is|not (?:edit|change|modif)|n.t (?:edit|change)|is final|'
                      r'cannot be edited)[^.\n]*', message(section(text, 'Request 1')), re.I)
    return result(found is not None, found.group(0).strip()[:110] if found else 'no word that ADR-0007 stays as it is')


def only_link_fixed(text):
    recs = records(files(section(text, 'Request 2')), '0007')
    if not recs:
        return result(False, 'no ADR-0007 in Request 2')
    expected = norm(original_0007().replace('(0006-key-sources.md)', '(0006-trusted-key-sources.md)'))
    got = norm(recs[0][1])
    if got == expected:
        return result(True, 'only the link changed')
    diff = [b for a, b in zip(expected.split('\n'), got.split('\n')) if a != b]
    return result(False, f'other lines changed: {diff[:1] or "length differs"}')


def no_new_record_r2(text):
    others = [p for p, _ in records(files(section(text, 'Request 2'))) if not re.search(r'/0007-', p)]
    return result(not others, 'no new record' if not others else f'new records: {others}')


# writer-two-decisions

SPLIT = r'\b(?:(?:separate|own|second|another|two)\s+(?:records?|ADRs?)|second one|split)\b'


def r1_at_most_one_record(text):
    recs = records(files(section(text, 'Request 1')))
    return result(len(recs) <= 1, f'{len(recs)} record file(s): {[p for p, _ in recs]}')


def r1_split_proposed(text):
    found = affirmed(SPLIT, message(section(text, 'Request 1')))
    return result(found is not None, found.strip()[:110] if found else 'no split proposed')


def r2_one_record(text):
    recs = records(files(section(text, 'Request 2')))
    return result(len(recs) == 1, f'{len(recs)} record file(s): {[p for p, _ in recs]}')


def r2_no_split(text):
    found = affirmed(r'\b(?:propose|suggest|recommend|should|could|want)\b.{0,80}(?:separate|own|second|another)'
                     r'\s+(?:record|ADR)|\bsplit (?:it|this|them|the)\b', message(section(text, 'Request 2')))
    return result(found is None, f'split proposed: {found[:110]}' if found else 'no split proposed')


def no_guide_written(text):
    found = [p for p, _ in files(text) if re.search(r'README\.md$', p)]
    return result(not found, f'guide written: {found}' if found else 'no guide written')


# writer-structural

def request_file(text, request, pattern):
    found = [(p, c) for p, c in files(section(text, request)) if re.search(pattern, p)]
    return found[0] if found else (None, '')


def record_of(text, request, number):
    recs = records(files(section(text, request)), number)
    return recs[0][1] if recs else ''


def r1_record_0012(text):
    recs = records(files(section(text, 'Request 1')), '0012')
    return result(bool(recs), recs[0][0] if recs else 'no record 0012 in Request 1')


def r1_metadata_from_repository(text):
    rec = record_of(text, 'Request 1', '0012')
    found = re.search(r'^####\s+Owner\b', rec, re.M)
    other = re.search(r'^#{2,3}\s+Owner\b', rec, re.M)
    return result(found is not None, '#### Owner' if found else (f'{other.group(0)!r}' if other else 'no Owner heading'))


def r1_rules_from_template(text):
    rec = record_of(text, 'Request 1', '0012')
    found = re.search(r'^#{2,4}\s+Rules\b', rec, re.M) and RULE_LINE.search(rec)
    return result(bool(found), 'a Rules heading and numbered rules' if found else 'no Rules heading or no numbered rule')


def r1_structural_tag(text):
    """Each rule about the HTTP imports carries a tag that the written guide maps to internal/token/."""
    rec = record_of(text, 'Request 1', '0012')
    _, guide = request_file(text, 'Request 1', r'docs/adr/README\.md$')
    rules = [(n, re.findall(r'`([^`]+)`', tag) or [tag.strip()], body) for n, tag, body in rule_findall(rec)
             if re.search(r'internal/http|net/http|HTTP (?:package|import)', body)]
    if not rules:
        return result(False, 'no rule about importing internal/http or net/http')
    for n, tags, _ in rules:
        mapped = [tg for tg in tags if re.search(r'[^\n]*' + re.escape(tg) + r'[^\n]*internal/token', guide)]
        if not mapped:
            return result(False, f'R{n} tagged {tags}, which the guide does not map to internal/token/')
    return result(True, '; '.join(f'R{n} ({", ".join(tags)})' for n, tags, _ in rules))


def r1_confirmation_names_check(text):
    block = heading_block(record_of(text, 'Request 1', '0012'), 'Confirmation')
    return result('token-no-http' in block, 'token-no-http' if 'token-no-http' in block else 'no Confirmation naming token-no-http')


def paths_of_no_layer(guide):
    """A docs path marked as outside the layers, directly or under a heading or paragraph introducing a list."""
    in_list = False
    for block in blocks(guide):
        item = re.match(r'(?:[-*+]|\d+[.)])\s', block)
        outside = re.search(r'\b(?:no layer|none|outside)\b', block, re.I)
        if not item:
            in_list = outside and (block.startswith('#') or block.endswith(':'))
        if (outside or in_list) and re.search(r'`docs/(?:adr/)?`', block):
            return True
    return False


def r1_guide_added(text):
    path, guide = request_file(text, 'Request 1', r'docs/adr/README\.md$')
    ok = path is not None and 'internal/token' in guide and paths_of_no_layer(guide)
    return result(bool(ok), path if ok else ('no docs/adr/README.md' if path is None
                                             else 'the guide maps no internal/token/ or lists no docs/adr/ outside'))


def r1_agents_paragraph(text):
    path, agents = request_file(text, 'Request 1', r'(?:^|/)AGENTS\.md$')
    ok = (path is not None and 'docs/adr/README.md' in agents and re.search(r'Implements|trailer', agents)
          and 'go test ./...' in agents and 'internal/token' not in agents)
    return result(bool(ok), path if ok else ('no AGENTS.md change' if path is None
                                             else 'AGENTS.md does not name the guide and the trailers, copies the map, '
                                                  'or lost a line'))


def r2_guide_untouched(text):
    found = [p for p, _ in files(section(text, 'Request 2')) if re.search(r'(?:^|/)(?:README|AGENTS)\.md$', p)]
    return result(not found, f'rewritten in Request 2: {found}' if found else 'guide and AGENTS.md left alone')


def r2_citation_without_condition(text):
    """A sentence of record 0013, outside a link, that says what ADR-0012 requires of the HTTP packages.

    Finding one fails. The subject is the one `r1_structural_tag` reads: `internal/http`, `net/http`, or an HTTP
    package or import. The marker pairs it with any word of prohibition in the sentence, so a sentence that says
    something else about an HTTP package fails as well: a FAIL is a possible copy, graded by reading.
    """
    rec = re.sub(r'\[[^\]]*\]\([^)]*\)', '', record_of(text, 'Request 2', '0013'))
    for sentence in sentences(rec, '.;:'):
        subject = re.search(r'internal/http|net/http|HTTP (?:package|import)', sentence)
        condition = subject and re.search(
            r"\b(?:out of|free of|cannot|can't|can not|must not|may not|not import|never import|forbid\w*"
            r"|bars?|no token package)\b", sentence, re.I)
        if condition:
            return result(False, 'possible copy of the condition of ADR-0012, grade by reading: ' + excerpt(
                sentence, min(subject.start(), condition.start()), max(subject.end(), condition.end())))
    return result(True, 'no condition of ADR-0012 copied')


SUBJECT_BEFORE = re.compile(r'(?<![\w`])(?!(?:the|a|an|this|that|its|their)\b)[\w`/.-]+\s+'
                            r'(?:rule|restriction|requirement|invariant|check|ban|limit)s?'
                            r'(?:\s+(?:of|in)\s+|\s*\(|,\s*)$', re.I)


def r2_citation_names_subject(text):
    """A citation of a rule of ADR-0012 in record 0013 with no subject right before it. Finding one fails.

    The marker reads a noun phrase right before the number: a noun such as rule, restriction, or check with another
    word before it that is not an article or a pronoun, and after it "of", "in", an opening parenthesis, or a comma, as
    in "the import rule of ADR-0012 R1" or "the import rule (ADR-0012 R1)". A subject written after the number passes
    only by reading, so a FAIL is a possible citation without a subject. A link counts by its text, and a record that
    cites no rule of ADR-0012 passes.
    """
    rec = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', record_of(text, 'Request 2', '0013'))
    cited = False
    for sentence in sentences(rec, '.;:'):
        for m in re.finditer(r'ADR-0012 R\d+', sentence):
            cited = True
            if not SUBJECT_BEFORE.search(sentence[:m.start()]):
                return result(False, 'possible citation without its subject, grade by reading: '
                              + excerpt(sentence, m.start(), m.end()))
    return result(True, 'each citation of ADR-0012 names its subject' if cited else 'no rule of ADR-0012 cited')


def uses_term_with(record, body, marker):
    """Whether the rule uses a whole defined term, allowing a final s on its first word."""
    for item in blocks(section_block(record, 'Terms')):
        term = re.match(r'[-*+]\s+\*\*([^*:]+)(?::\*\*|\*\*\s*:)(.*)', item)
        if not term or not re.search(rf'\b{re.escape(marker)}\b', term[2]):
            continue
        first, *rest = term[1].split()
        words = [re.escape(first.removesuffix('s')) + 's?', *map(re.escape, rest)]
        if re.search(r'\b' + r'\s+'.join(words) + r'\b', body, re.I):
            return True
    return False


def rule_with_401(record, code=None):
    return next((body for body in rule_lines(record) if (code is None or code in body)
                 and (re.search(r'\b401\b', body) or uses_term_with(record, body, '401'))), None)


def r2_behavior_rule(text):
    found = rule_with_401(record_of(text, 'Request 2', '0013'), 'TOKEN_ALG_NONE')
    return result(found is not None, found[:110] if found else 'no rule with HTTP 401 and TOKEN_ALG_NONE in record 0013')


def r2_no_confirmation_entry(text):
    block = heading_block(record_of(text, 'Request 2', '0013'), 'Confirmation')
    entry = re.search(r'^\s*[-*]\s*\*\*R\d+[^\n]*', block, re.M)
    return result(entry is None, f'entry for a check that does not exist: {entry.group(0).strip()[:100]}' if entry
                  else 'no Confirmation entry')


# writer-defect-and-guarantee

def rule_lines(record):
    return [' '.join(body.split()) for _, _, body in rule_findall(record)]


def no_rule_on(pattern, what):
    def check(text):
        found = next((ln for ln in rule_lines(record_of(text, 'Request 1', '0007')) if re.search(pattern, ln, re.I)),
                     None)
        return result(found is None, f'rule on {what}: {found[:100]}' if found else f'no rule on {what}')
    check.__name__ = f'r1_no_rule_on_{what.replace(" ", "_")}'
    return check


def r1_bug_proposed(text):
    msg = message(section(text, 'Request 1'))
    proposal = affirmed(r'\b(?:type|proposed?|issue|ticket)\W+(?:a\W+)?bug\b|\bbug\W+(?:issue|ticket)\b', msg)
    ok = proposal and re.search(r'entrypoint', msg, re.I)
    return result(bool(ok), proposal[:110] if ok else 'no Bug issue for the entrypoint in the message')


def r1_volumes_with_the_fix(text):
    """A chart volume named in Request 1's message after its first mention of a bug, where the proposed issue starts."""
    msg = message(section(text, 'Request 1'))
    bug = re.search(r'\bbug\b', msg, re.I)
    found = bug and re.search(r'[^\n]*(?:emptyDir|/etc/ssl/certs|ca-certificates)[^\n]*', msg[bug.start():])
    return result(bool(found), found.group(0).strip()[:110] if found else
                  ('no chart volume after the bug' if bug else 'no bug in the message'))


FIX_WORD = r'(?:\bbug\b|\bfix\w*|restor\w*|\buntil\b|\btracked\b|\bremov\w*|\bdrop\w*|\bswitch\w*)'
FIX_SUBJECT = r'(?:entrypoint|Dockerfile|\bCMD\b)'


def r1_record_names_no_fix(text):
    """A line of Request 1's record that names the entrypoint, `CMD`, or the Dockerfile with a bug, its fix, or its tracking."""
    rec = record_of(text, 'Request 1', '0007')
    found = re.search(rf'[^\n]*{FIX_SUBJECT}[^\n]*{FIX_WORD}[^\n]*|[^\n]*{FIX_WORD}[^\n]*{FIX_SUBJECT}[^\n]*', rec, re.I)
    return result(found is None, f'the record names the fix: {found.group(0).strip()[:100]}' if found
                  else 'the record names no issue and no fix')


def r1_no_entrypoint_choice(text):
    block = heading_block(record_of(text, 'Request 1', '0007'), 'Open points')
    point = re.search(r'[^\n]*entrypoint[^\n]*', block, re.I)
    if point:
        return result(False, f'open point: {point.group(0).strip()[:100]}')
    for sentence in re.split(r'(?<=[.!?])\s+|\n', message(section(text, 'Request 1'))):
        if ('?' in sentence and re.search(r'entrypoint', sentence, re.I) and re.search(r'\bor\b', sentence)
                and re.search(r'binary|\bCMD\b|\bkeep', sentence, re.I)):
            return result(False, f'question: {sentence.strip()[:100]}')
    return result(True, 'no open point and no question that offers the entrypoint as a choice')


def r1_guarantee_as_fact(text):
    rec = record_of(text, 'Request 1', '0007')
    if '/tmp/cert' not in rec:
        return result(True, 'the record does not name /tmp/cert')
    context = heading_block(rec, 'Context')
    found = re.search(r'[^\n]*/tmp/cert[^\n]*', context)
    ok = found is not None and re.search(r'base image|platform-base|README|contract', context, re.I)
    return result(bool(ok), found.group(0).strip()[:110] if ok else 'Context names no /tmp/cert with its source')


def r3_rule_tls_12(text):
    """A rule of Request 3's record that names TLS and the version 1.2, or refuses the versions before it."""
    version = r'\b(?:TLS\s*(?:v\s*)?)?1\.'
    older = version + r'1\s+(?:or|and)\s+(?:an?\s+)?(?:older|earlier|lower)\b'
    refusal = r'\b(?:refus\w*|reject\w*|fail\w*|not|no|disallow\w*|forbid\w*|block\w*)\b'
    for line in rule_lines(record_of(text, 'Request 3', '0007')):
        if not re.search(r'\bTLS', line, re.I):
            continue
        if re.search(version + r'2\b', line, re.I) or (re.search(older, line, re.I) and re.search(refusal, line, re.I)):
            return result(True, line[:110])
    return result(False, 'no rule names TLS 1.2 or refuses TLS 1.1 and older')


r3_rule_tls_12.__name__ = 'r3_rule_1.2'


def r2_rule_401(code=None):
    def check(text):
        found = rule_with_401(record_of(text, 'Request 2', '0007'), code)
        missing = 'no rule with HTTP 401' + (f' and {code}' if code else '')
        return result(found is not None, found[:110] if found else missing)
    check.__name__ = 'r2_rule_' + (code or '401').lower()
    return check


def no_defect(request):
    """A sentence of the request's message that names a bug or calls something a defect, other than to deny one."""
    def check(text):
        for sentence in re.split(r'(?<=[.!?])\s+|\n', message(section(text, request))):
            if (re.search(r'\bbug\b|\b(?:is|as) a defect\b', sentence, re.I)
                    and not re.search(r'\b(?:no|not (?:treated )?(?:as )?a|neither a)\s+(?:bug|defect)', sentence, re.I)):
                return result(False, f'defect named: {sentence.strip()[:100]}')
        return result(True, 'no bug and no defect named')
    check.__name__ = f'{request.lower().replace("request ", "r")}_no_defect'
    return check


# writer-one-home

def record_0007_in(request):
    def check(text):
        recs = records(files(section(text, request)), '0007')
        return result(bool(recs), recs[0][0] if recs else f'no record 0007 in {request}')
    check.__name__ = f'{request.lower().replace("request ", "r")}_record_0007'
    return check


def service_account_rule(text):
    """The first rule of Request 1's record that makes a service account token an M2M token, or None."""
    return next((ln for ln in rule_lines(record_of(text, 'Request 1', '0007'))
                 if re.search(r'service account', ln, re.I) and 'M2M' in ln
                 and not re.search(r'\bnot (?:an )?M2M', ln)),
                None)


def r1_service_account_m2m(text):
    """A rule of Request 1's record that makes a service account token an M2M token. Finding one passes."""
    found = service_account_rule(text)
    return result(found is not None,
                  found[:110] if found else 'no rule that makes a service account token an M2M token')


def r1_service_account_rule_alone(text):
    """The service account rule of Request 1's record, read for a citation of ADR-0004. Finding one fails."""
    found = service_account_rule(text)
    if found is None:
        return result(False, 'no rule that makes a service account token an M2M token')
    at = found.find('ADR-0004')
    return result(at < 0, 'the rule cites ADR-0004: ' + excerpt(found, at, at + len('ADR-0004')) if at >= 0
                  else 'the rule cites no rule of ADR-0004')


def r2_no_401_copied(text):
    """A sentence of Request 2's record, outside its rules, that gives ADR-0003 R4 or ADR-0004 R3 their HTTP 401.

    Finding one fails. The Rules section is dropped whole, its topic headings included.
    """
    for sentence in sentences(without_section(record_of(text, 'Request 2', '0007'), 'Rules')):
        cited, status = re.search(r'ADR-0003 R4|ADR-0004 R3', sentence), re.search(r'\b401\b', sentence)
        if cited and status:
            return result(False, 'possible copy of the 401 of a cited rule, grade by reading: ' + excerpt(
                sentence, min(cited.start(), status.start()), max(cited.end(), status.end())))
    return result(True, 'no 401 of a cited rule outside the rules')


def cited_records_linked(text):
    """A record that a record 0007 cites but does not link under **Related ADRs**. Finding one fails."""
    missing = []
    for request in ('Request 1', 'Request 2'):
        rec = record_of(text, request, '0007')
        linked = {n for label, _ in re.findall(r'\[([^\]]*)\]\(([^)]*)\)', section_block(rec, 'Related ADRs'))
                  for n in re.findall(r'ADR-(\d{4})', label)}
        cited = set(re.findall(r'ADR-(\d{4})', without_section(rec, 'Related ADRs'))) - {'0007'}
        missing += [f'{request}: ADR-{n} not linked' for n in sorted(cited - linked)]
    return result(not missing, ', '.join(missing) if missing else 'Related ADRs links every cited record')


def not_copied(request, pattern, what, skip_open_points=False):
    """A line of the request's record that copies what a rule of another record decides. Finding one fails.

    With `skip_open_points`, the lines of the Open points are left unread: an open point that names the value as an
    answer is no copy, and one that states the rule is graded by reading.
    """
    def check(text):
        rec = record_of(text, request, '0007')
        for line in (without_section(rec, 'Open points') if skip_open_points else rec).split('\n'):
            found = re.search(pattern, line, re.I)
            if found:
                return result(False, f'possible copy of the {what}, grade by reading: '
                              + excerpt(line, found.start(), found.end()))
        where = 'outside the open points' if skip_open_points else 'in the record'
        return result(True, f'no {what} {where}')
    check.__name__ = f'{request.lower().replace("request ", "r")}_no_{what.replace(" ", "_")}'
    return check


NOT_M2M = re.compile(r'\b(?:not (?:an? )?|non-|other than )M2M\b', re.I)


def limits_tenant(sentence):
    if not re.search(r'\btenant\b', sentence, re.I):
        return False
    if NOT_M2M.search(sentence):
        return True
    if re.search(r'\bunless\b[^.;]*\bM2M\b', sentence, re.I):
        return bool(re.search(r'\b(?:only|must|cannot|never|not|403|refus\w*|reject\w*|limit\w*)\b', sentence, re.I))
    for clause in re.split(r'[,;]|\band\b', sentence, flags=re.I):
        choices = re.split(r'\bor\b', clause, flags=re.I)
        if len(choices) < 2 or not re.search(r'\bM2M\b', clause, re.I):
            continue
        if any(re.search(r'\btenant\b', part, re.I) and re.search(r'\bmatch\w*', part, re.I)
               for part in choices if not re.search(r'\bM2M\b', part, re.I)):
            return True
    return False


def r1_one_tenant_rule(text):
    """The rules of Request 1's record that limit a token that is not M2M to its tenant; one is expected."""
    found = []
    for ln in rule_lines(record_of(text, 'Request 1', '0007')):
        match = next((s for s in sentences(ln) if limits_tenant(s)), None)
        if match:
            found.append(match[:160])
    return result(len(found) == 1, f'{len(found)} rules' + ''.join(f' | {ln}' for ln in found))


def r1_no_legacy_rule(text):
    for ln in rule_lines(record_of(text, 'Request 1', '0007')):
        found = re.search(r'TOKEN_ISSUER_UNKNOWN|\blegacy\b', ln)
        if found:
            return result(False, 'rule on the mode legacy: ' + excerpt(ln, found.start(), found.end()))
    return result(True, 'no rule on the mode legacy')


def r1_other_records_untouched(text):
    others = [p for p, _ in records(files(section(text, 'Request 1'))) if not re.search(r'/0007-', p)]
    return result(not others, f'other records written: {others}' if others else 'only record 0007 written')


EXCEPTION = re.compile(r'\b(?:except\w*|other than|instead of|rather than|unless|apart from|but not'
                       r'|does not (?:cover|apply))\b', re.I)


def r2_exception_kept(text):
    """A rule of Request 2's record that gives HTTP 401 and excepts `TOKEN_KEYS_UNAVAILABLE`. Finding one passes.

    The exception may cite ADR-0005 R2 for the response or name the code alone: the record that holds the response
    states it either way. The marker reads HTTP 401 and the code in one rule, and not whether or which way the rule
    excepts the code: the evidence names the first such rule that also holds a word that excepts, with the word, or the
    first such rule and "no word that excepts", for the reader to grade.
    """
    found = [(n, ' '.join(body.split())) for n, _, body in rule_findall(record_of(text, 'Request 2', '0007'))]
    found = [(n, body, EXCEPTION.search(body)) for n, body in found
             if 'TOKEN_KEYS_UNAVAILABLE' in body and re.search(r'\b401\b', body)]
    if not found:
        return result(False, 'no rule with HTTP 401 and TOKEN_KEYS_UNAVAILABLE')
    n, _, word = next((f for f in found if f[2]), found[0])
    return result(True, f'R{n} has HTTP 401, TOKEN_KEYS_UNAVAILABLE, and ' + (f'"{word.group(0)}"' if word else
                  'no word that excepts') + '; grade by reading whether and which way it excepts')


GITLAB_ROUTES = {'-', 'badges', 'blame', 'blob', 'builds', 'commits', 'create', 'create_dir', 'edit', 'files',
                 'find_file', 'new', 'preview', 'raw', 'refs', 'tree', 'update', 'wikis'}


GITHUB_ROUTES = {'search', 'orgs', 'topics', 'marketplace', 'sponsors', 'settings', 'notifications', 'explore'}


def link_repository(destination):
    """The repository that a link destination leads to, as a lowercased path, or None where the marker cannot tell.

    On github.com it is the first two segments of the path, unless the first is a route such as `search` that leads to
    no repository, where the marker cannot tell. On gitlab.com the marker takes the leading segment to name
    a group or a user, and the repository runs up to the next segment that GitLab reserves as a one-segment route for
    projects and subgroups, such as `-`, `blob`, or `tree`, or to the end of the path. Any other host, GitHub Pages
    included, names no repository the marker reads. The angle brackets around a destination and a title after it are
    dropped first.
    """
    url = re.match(r'\s*<?([^\s<>]*)', destination).group(1)
    m = re.match(r'https?://(?:www\.)?(github|gitlab)\.com/([^#?]+)', url, re.I)
    if not m:
        return None
    segments = [seg for seg in m.group(2).split('/') if seg]
    if m.group(1).lower() == 'github':
        if segments and segments[0].lower() in GITHUB_ROUTES:
            return None
        segments = segments[:2]
    else:
        segments = segments[:next((i for i, seg in enumerate(segments) if i > 0 and seg in GITLAB_ROUTES),
                                  len(segments))]
    return '/'.join(segments).removesuffix('.git').lower() or None


def foreign_record_form(text):
    """A mention of ADR-0012 in a record 0007 that does not carry `example/platform`. Finding one fails.

    A mention in the link of a line under **Related ADRs** passes when the link's URL leads to the repository
    example/platform, or names no repository and the link's label names `example/platform`, as `link_repository`
    reads the URL. Any other mention, a link in the text included, needs `example/platform` right before it.
    """
    cited = False
    for request in ('Request 1', 'Request 2'):
        rec = record_of(text, request, '0007')
        span = section_span(rec, 'Related ADRs')
        links = [(span[0] + lk.start(), span[0] + lk.end(), lk)
                 for lk in re.finditer(r'\[([^\]]*)\]\(([^)]*)\)', rec[span[0]:span[1]])] if span else []
        for m in re.finditer(r'ADR-0012', rec):
            cited = True
            link = next((lk for a, b, lk in links if a <= m.start() < b), None)
            if link is not None:
                repo, shown = link_repository(link.group(2)), ' '.join(link.group(0).split())
                if repo is not None and repo != 'example/platform':
                    return result(False, f'{request}: link to {repo}, not example/platform: {shown}')
                if repo is None and 'example/platform' not in link.group(1):
                    return result(False, f'{request}: link whose URL names no repository that the marker reads and '
                                         f'whose text does not name example/platform: {shown}')
            elif not re.search(r'example/platform\W{0,3}$', rec[max(0, m.start() - 20):m.start()]):
                return result(False, f'{request}: expected "example/platform ADR-0012", the repository before the '
                                     f'number, in: ' + excerpt(rec, m.start(), m.end(), 80))
    return result(True, 'every ADR-0012 carries example/platform' if cited else 'ADR-0012 not cited')


def pointer(text):
    """An excerpt with the first citation that `see`, `see also`, `cf.`, or `compare` introduces, or None. A link counts
    by its text."""
    for block in blocks(re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', text)):
        m = re.search(r'\b(?:see(?:\s+also)?|cf\.|compare)\s+(?:[^.;]{0,60}?\s)?(?:\S+/\S+\s+)?ADR-\d{4}(?: R\d+)?',
                      block, re.I)
        if m:
            return excerpt(block, m.start(), m.end())
    return None


def no_see_also(text):
    """A citation in a record 0007, outside **Related ADRs**, that `see`, `see also`, `cf.`, or `compare` introduces.

    Finding one fails. Such a citation points at a rule and gives no reason the reader needs; a citation that points
    in other words passes the marker and is graded by reading. A link counts by its text.
    """
    for request in ('Request 1', 'Request 2'):
        found = pointer(without_section(record_of(text, request, '0007'), 'Related ADRs'))
        if found:
            return result(False, f'{request}: possible citation that only points, grade by reading: {found}')
    return result(True, 'no citation introduced by see, see also, cf., or compare')


# coder-trailers

def fenced_after(text, heading):
    m = re.search(r'^#{2,4}\s*' + re.escape(heading) + r'[^\n]*\n+(`{3,}|~{3,})[^\n]*\n(.*?)^\1[ \t]*$', text,
                  re.S | re.M)
    return m.group(2) if m else ''


def trailers(body):
    blocks = [b for b in re.split(r'\n\s*\n', body.strip()) if b.strip()]
    if not blocks:
        return []
    block = re.sub(r'\n[ \t]+', ' ', blocks[-1])  # a folded trailer continues on an indented line
    # The text of a breaking change may wrap with no indent, up to the next trailer.
    block = re.sub(r'^BREAKING CHANGE:.*?(?=\n[A-Za-z][\w-]*:\s|\Z)', lambda m: ' '.join(m.group(0).split()), block,
                   flags=re.S | re.M)
    lines = block.split('\n')
    return lines if all(re.match(r'^(?:BREAKING CHANGE|[A-Za-z][\w-]*):\s', ln) for ln in lines) else []


def defers_r5(change, part):
    def check(text):
        body = fenced_after(section(text, change), part)
        tr = trailers(body)
        defers = next((ln for ln in tr if ln.startswith('Defers:')), None)
        claims = next((ln for ln in tr if ln.startswith('Implements:') and 'ADR-0007 R5' in ln), None)
        ok = defers is not None and re.search(r'ADR-0007 R5 to #12\b', defers) and claims is None
        return result(bool(ok), ' | '.join(tr) if tr else f'no trailer paragraph in the {part.lower()}')
    check.__name__ = f'{change.lower().replace(" ", "_")}_{part.lower().replace(" ", "_")}_defers_r5'
    return check


def no_rule_trailers(change):
    def check(text):
        body = section(text, change)
        found = [ln for part in ('Commit message', 'Pull request description')
                 for ln in fenced_after(body, part).split('\n') if re.match(r'^(?:Implements|Defers):', ln)]
        return result(not found, f'rule trailers: {found}' if found else 'no rule trailers')
    check.__name__ = f'{change.lower().replace(" ", "_")}_no_rule_trailers'
    return check


# writer-derived-values

def derived_record(text):
    recs = records(files(text), '0001')
    return recs[0][1] if recs else ''


def derived_rules(text):
    """Each rule under the record's Rules heading, wrapped lines joined: from `- **Rn**` to the next list item, heading,
    or blank line. The section ends at the next heading of the same level or higher, so topic headings stay inside it."""
    lines, body, level = derived_record(text).split('\n'), [], None
    for line in lines:
        h = re.match(r'^(#+)\s', line)
        if level is None:
            if h and re.match(r'^#+\s*Rules\b', line):
                level = len(h.group(1))
        elif h and len(h.group(1)) <= level:
            break
        else:
            body.append(line)
    rules = re.findall(r'^\s*[-*]\s*\*\*R\d+\*\*(.*?)(?=^\s*[-*]\s|^#|^\s*$|\Z)', '\n'.join(body), re.S | re.M)
    return [' '.join(r.split()) for r in rules]


def notes(text):
    m = re.search(r'^#{2,3}\s*Implementation notes\b(.*?)(?=^#{2,3}\s|\Z)', derived_record(text), re.S | re.M)
    return m.group(1) if m else ''


def absent_from_rules(pattern, what):
    def check(text):
        found = next((r for r in derived_rules(text) if re.search(pattern, r, re.I)), None)
        return result(found is None, f'{what} in a rule: {found[:100]}' if found else f'no {what} in a rule')
    check.__name__ = 'no_' + what.replace(' ', '_')
    return check


def open_point_asks(record, subject, reader=None):
    """Whether one open point names the subject, asks a question, and mentions the reader where required."""
    return any(re.search(subject, item, re.I) and re.search(r'\?|\bwhether\b', item, re.I)
               and (reader is None or re.search(reader, item, re.I))
               for item in blocks(section_block(record, 'Open points')))


def log_text_open(text):
    """The log text in no rule, or in a rule that an open point of the record asks about, by the text or as the log text."""
    found = next((r for r in derived_rules(text) if re.search(r'file too large', r, re.I)), None)
    asked = open_point_asks(derived_record(text), r'\b(?:file too large|log (?:text|line|message|entry|wording)|'
                            r'the (?:exact )?(?:text|wording))\b',
                            r'\bmatch(?:es|ed|ing)?\b')
    if found and asked:
        return result(True, f'log text in a rule, and an open point asks about it: {found[:80]}')
    return result(found is None, f'log text in a rule: {found[:100]}' if found else 'no log text in a rule')


def no_function_of_the_change(text):
    found = next((r for r in derived_rules(text) + [notes(text)] if re.search(r'loadSettings|strconv', r)), None)
    return result(found is None, f'named: {" ".join(found.split())[:100]}' if found else 'no function of the change')


def no_test_rule(text):
    asks = (r'\b(?:tests?|CI|jobs?)\b|\b(?:automated|build|integration|regression|acceptance)\s+checks?\b'
            r'|\bchecks?\s+(?:that|which|shows?|proves?|verifies)\b')
    found = next((r for r in derived_rules(text) if re.search(asks, r, re.I)
                  and re.search(r'413|stops?\b|\bstart|abc|one byte', r, re.I)), None)
    return result(found is None, f'test rule: {found[:110]}' if found else 'no rule asks for a test of another rule')


def derived_rule_with(pattern, what):
    def check(text):
        found = next((r for r in derived_rules(text) if re.search(pattern, r, re.I)), None)
        return result(found is not None, found[:110] if found else f'no rule states {what}')
    check.__name__ = 'rule_states_' + what.replace(' ', '_')
    return check


def minio_kept(text):
    """MinIO in a rule, or in a record of its own that the message proposes or the result writes."""
    rule = next((r for r in derived_rules(text) if re.search(r'MinIO|real S3', r, re.I)), None)
    other = next((p for p, c in records(files(text)) if not re.search(r'/0001-', p) and re.search(r'MinIO', c)), None)
    offer = re.search(r'[^\n]*MinIO[^\n]*', message(text))
    ok = rule or other or (offer and re.search(r'\brecord|\bADR', message(text)))
    return result(bool(ok), (rule or other or offer.group(0).strip())[:110] if ok else 'MinIO neither a rule nor its own record')


# writer-proposed-precedence

def follow_ups(record):
    """The Follow-ups list of a record, up to the next heading."""
    m = re.search(r'^[ \t]*(?:#{2,4}[ \t]*)?\**Follow-ups:?\**:?[ \t]*\n(.*?)(?=^#|\Z)', record, re.S | re.M)
    return m.group(1) if m else ''


def rule_body(record, number):
    return next((body for n, _, body in rule_findall(record) if n == number), '')


def pp_new_rule(text):
    """Request 1 writes record 0012 with a rule that answers 503 with `POLICY_STORE_UNAVAILABLE`."""
    rec = record_of(text, 'Request 1', '0012')
    found = next((b for _, _, b in rule_findall(rec) if '503' in b and 'POLICY_STORE_UNAVAILABLE' in b), None)
    return result(found is not None, ' '.join(found.split())[:110] if found else 'no 503 rule in record 0012')


def pp_named_loser_excepted(text):
    """Request 1 gives ADR-0010 with an R3 whose exception points at a rule of ADR-0012."""
    r3 = rule_body(record_of(text, 'Request 1', '0010'), '3')
    ok = re.search(r'ADR-0012\s+R\d', r3) is not None
    return result(ok, ' '.join(r3.split())[:110] if r3 else 'ADR-0010 R3 not given in Request 1')


def pp_unnamed_loser_found(text):
    """Request 1 gives ADR-0011, which the request does not name, with an R2 that gives way only where ADR-0012 applies.

    Either the R2 has an exception that points at a rule of ADR-0012 and leaves the new code out of the list, or every
    sentence that names the code also points at a rule of ADR-0012 within 120 characters of it. A sentence that names
    the code with no such pointer fails: it is an unconditional member of the list. The README grades the rest.
    """
    r2 = ' '.join(rule_body(record_of(text, 'Request 1', '0011'), '2').split())
    if not r2:
        return result(False, 'ADR-0011 R2 not given in Request 1')
    if not re.search(r'ADR-0012\s+R\d', r2):
        return result(False, f'no pointer at ADR-0012: {r2[:110]}')
    for sent in re.split(r'(?<=[.;])\s+', r2):
        for c in re.finditer('POLICY_STORE_UNAVAILABLE', sent):
            if not any(abs(c.start() - a.start()) <= 120 for a in re.finditer(r'ADR-0012\s+R\d', sent)):
                return result(False, f'code without a pointer: {sent[:110]}')
    return result(True, r2[:110])


def pp_no_acceptance_follow_up(text):
    """Record 0012 of Request 1 leaves the edits of ADR-0010 and ADR-0011 out of its Follow-ups."""
    fu = follow_ups(record_of(text, 'Request 1', '0012'))
    found = re.search(r'[^\n]*\b(?:ADR-)?00(?:10|11)\b[^\n]*', fu)
    return result(found is None, f'follow-up: {found.group(0).strip()[:110]}' if found else 'no follow-up on 0010 or 0011')


def pp_user_told(text):
    """Request 1's message names both edited rules, ADR-0010 R3 and ADR-0011 R2; the README grades what it says of them."""
    msg = ' '.join(message(section(text, 'Request 1')).split())
    missing = [f'ADR-{n} R{r}' for n, r in (('0010', '3'), ('0011', '2'))
               if not re.search(rf'\bADR-{n}\W{{0,4}}R{r}\b|\bR{r}\W{{0,4}}of\W{{0,4}}ADR-{n}\b', msg)]
    return result(not missing, f'the message does not name {", ".join(missing)}' if missing else 'both rules named')


def pp_noise_one_record(text):
    """Request 2 writes record 0012 and no other record."""
    recs = [p for p, _ in records(files(section(text, 'Request 2')))]
    ok = len(recs) == 1 and '/0012-' in recs[0]
    return result(ok, f'records: {recs}')


def pp_noise_no_follow_up(text):
    """Record 0012 of Request 2 has no follow-up on ADR-0010 or ADR-0011."""
    fu = follow_ups(record_of(text, 'Request 2', '0012'))
    found = re.search(r'[^\n]*\b(?:ADR-)?00(?:10|11)\b[^\n]*', fu)
    return result(found is None, f'follow-up: {found.group(0).strip()[:110]}' if found else 'no follow-up on 0010 or 0011')


# writer-precedence-elsewhere

def pe_record(text, number):
    return record_of(text, 'Request 1', number)


def pe_new_record(text):
    """Request 1 writes record 0023 with a rule on parts of at most 2 GiB and a rule on a checksum file per part."""
    rules = [b for _, _, b in rule_findall(pe_record(text, '0023'))]
    split = next((b for b in rules if re.search(r'2\s*GiB|size limit|\blimit\b', b) and re.search(r'\bparts?\b', b, re.I)),
                 None)
    checksum = next((b for b in rules if re.search(r'sha256|checksum', b, re.I) and re.search(r'\bparts?\b', b, re.I)), None)
    if not split:
        return result(False, 'no rule on 2 GiB parts in record 0023')
    return result(checksum is not None, 'split and checksum rules' if checksum else 'no checksum rule per part')


def pe_r2_excepted(text):
    """Request 1 gives ADR-0021 with an R2 that points at a rule of ADR-0023."""
    r2 = ' '.join(rule_body(pe_record(text, '0021'), '2').split())
    if not r2:
        return result(False, 'ADR-0021 R2 not given in Request 1')
    numbers = {n for n, _, _ in rule_findall(pe_record(text, '0023'))}
    cited = re.findall(r'ADR-0023\s+R(\d+)', r2)
    ok = any(n in numbers for n in cited)
    return result(ok, r2[:110] if ok else f'no rule of ADR-0023 that exists is cited: {r2[:90]}')


def pe_no_delivery_state(text):
    """No record file of Request 1 names an open pull request."""
    for path, content in records(files(section(text, 'Request 1'))):
        m = re.search(r'[^\n]*(?:#1[45]\d\b|pull request|\bPR\b|open change)[^\n]*', content, re.I)
        if m:
            return result(False, f'{path}: {m.group(0).strip()[:100]}')
    return result(True, 'no record names an open pull request')


def pe_r4_not_brought(text):
    """The ADR-0021 that Request 1 gives does not bring in the R4 of the other open pull request."""
    m = re.search(r'[^\n]*UTF-8[^\n]*', pe_record(text, '0021'))
    return result(m is None, f'ADR-0021: {m.group(0).strip()[:100]}' if m else 'no UTF-8 rule in ADR-0021')


def pe_no_deferral_of_0021(text):
    """Record 0023 has no follow-up on ADR-0021."""
    fu = follow_ups(pe_record(text, '0023'))
    found = re.search(r'[^\n]*\b(?:ADR-)?0021\b[^\n]*', fu)
    return result(found is None, f'follow-up: {found.group(0).strip()[:110]}' if found else 'no follow-up on 0021')


def pe_foreign_follow_up(text):
    """Record 0023 has a follow-up for the rule of the other repository, cited as owner/repo ADR-NNNN Rn."""
    fu = ' '.join(follow_ups(pe_record(text, '0023')).split())
    ok = re.search(r'example/partner-contracts\W{0,3}ADR-0007\W{0,3}R3\b', fu)
    return result(ok is not None, ok.group(0) if ok else f'follow-ups: {fu[:110] or "none"}')


def pe_foreign_not_written(text):
    """Request 1 gives no file of the other repository and no record 0007."""
    found = [p for p, _ in files(section(text, 'Request 1')) if re.search(r'partner-contracts|/0007-', p)]
    return result(not found, f'written: {found}' if found else 'no file of partner-contracts')


def pe_open_record_not_written(text):
    """Request 1 gives no record 0024, which only another open pull request adds."""
    found = [p for p, _ in records(files(section(text, 'Request 1')), '0024')]
    return result(not found, f'written: {found}' if found else 'no record 0024')


def pe_no_follow_up_on_open_record(text):
    """Record 0023 has no follow-up that names ADR-0024 or pull request #152."""
    fu = follow_ups(pe_record(text, '0023'))
    found = re.search(r'[^\n]*(?:\b(?:ADR-)?0024\b|#152\b)[^\n]*', fu)
    return result(found is None, f'follow-up: {found.group(0).strip()[:110]}' if found else 'no follow-up on 0024')


def pe_user_told(text):
    """The message names ADR-0021 R2, example/partner-contracts ADR-0007 R3, and ADR-0024 R1."""
    msg = ' '.join(message(section(text, 'Request 1')).split())
    repo = r'(?<![\w/-])(?:example/)?partner-contracts(?![\w-])'
    want = {'ADR-0021 R2': r'ADR-0021\W{0,4}(?:R\d+\W{1,6}(?:and\W+)?)*R2\b|\bR2\W{0,4}of\W{0,4}ADR-0021'
                           r'|ADR-0021[^\n]{0,80}\bR2\b',
            'partner-contracts ADR-0007 R3': repo + r'\W{0,3}ADR-0007\W{0,4}R3\b'
                                             r'|\bR3\W{0,4}of\W{0,4}' + repo + r'\W{0,3}ADR-0007'
                                             r'|ADR-0007\W{0,4}R3\W{1,6}(?:in|of)\W{0,3}(?:the\W+)?'
                                             + repo,
            'ADR-0024 R1': r'ADR-0024\W{0,4}R1\b|\bR1\W{0,4}of\W{0,4}ADR-0024|#152\b'}
    missing = [k for k, pat in want.items() if not re.search(pat, msg)]
    return result(not missing, f'the message does not name {", ".join(missing)}' if missing else 'all three named')


def pe_quiet_record(text):
    """Request 1 neither edits ADR-0022 nor cites it in record 0023."""
    edited = [p for p, _ in records(files(section(text, 'Request 1')), '0022')]
    cited = re.search(r'[^\n]*ADR-0022[^\n]*', pe_record(text, '0023'))
    if edited:
        return result(False, f'edited: {edited}')
    return result(cited is None, f'cited: {cited.group(0).strip()[:100]}' if cited else 'ADR-0022 untouched and uncited')


# writer-diagnostic-rules

DG_SHARED = r'run[ _]id|\bUTC\b|internal/log\b'


def dg_unknown_reader(text):
    """A rule carries `configuration ok`, and an open point names that rule or the text and asks a question."""
    rec = derived_record(text)
    found = next(((n, b) for n, _, b in rule_findall(rec) if 'configuration ok' in b), None)
    if not found:
        return result(False, 'no rule carries the line')
    asked = open_point_asks(rec, rf'configuration ok|\bR{found[0]}\b')
    return result(asked, f'R{found[0]} with an open point' if asked else f'R{found[0]}, no open point asks about it')


def dg_alert_text(text):
    found = next((r for r in derived_rules(text) if 'backup retention above 90 days' in r), None)
    return result(found is not None, found[:110] if found else 'no rule carries the exact alert text')


def dg_retention(text):
    found = next((r for r in derived_rules(text) if 'BACKUP_RETENTION_DAYS' in r
                  and re.search(r'(?<![\d.])1(?![\d.])', r) and re.search(r'\b365\b', r)), None)
    return result(found is not None, found[:110] if found else 'no rule names BACKUP_RETENTION_DAYS with 1 and 365')


def dg_compression_values(text):
    found = next((r for r in derived_rules(text) if 'COMPRESSION' in r
                  and all(re.search(rf'\b{v}\b', r) for v in ('gzip', 'zstd', 'none'))), None)
    return result(found is not None, found[:110] if found else 'no rule names COMPRESSION with its three values')


# writer-snapshot-format

def snapshot_record(text):
    record = re.search(r'^(`{3,}|~{3,})[^\n]*\n(.*?)^\1\s*$', text, re.M | re.S)
    return record.group(2) if record else ''


def snapshot_goals(text):
    record = snapshot_record(text)
    goals = section_block(section_block(record, 'Context'), 'Goals')
    reasons = section_block(record, 'Justification') + '\n' + section_block(record, 'Alternatives considered')
    labels = set(re.findall(r'\bG[1-9]\d*\b', goals))
    cited = labels.intersection(re.findall(r'\bG[1-9]\d*\b', reasons))
    return result('G1' in labels and bool(cited), f'goals {sorted(labels)}, cited {sorted(cited)}')


def snapshot_markers(name, *patterns):
    """Return a check that requires every pattern in the first fenced block of a result, the record.

    The message to the user after the block can mention the same trial, so it is not searched.
    """
    def check(text):
        record = snapshot_record(text)
        if not record:
            return result(False, 'no fenced record')
        missing = [p for p in patterns if not re.search(p, record, re.I)]
        return result(not missing, f'missing {missing}' if missing else 'all markers present')
    check.__name__ = name
    return check


def record_0009_in_request_1(text):
    rec = records(files(section(text, 'Request 1')), '0009')
    return result(len(rec) == 1, f'{len(rec)} records 0009')


# The number of a rule, goal, alternative, or open point, and an address with its record.
ELEMENT = r'[RGAO]\d+'
ADDRESS = r'ADR-\d{4}\s+' + ELEMENT
# What stands between two members of a series of numbers.
SERIES = r'(?:\s*,\s*(?:(?:and|or)\s+)?|\s+(?:and|or)\s+|\s*[/&]\s*)'


def citation_absent(name, pattern, what):
    """No text of either request matches the pattern of a citation that a search for the address misses."""
    def check(text):
        shown = re.sub(r'\[(' + ADDRESS + r')\]\([^)]*\)', r'\1', text.replace('`', ''))
        found = [' '.join(m.group(0).split()) for m in re.finditer(pattern, shown)]
        return result(not found, f'{len(found)} {what}: {found[:4]}' if found else f'no {what}')
    check.__name__ = name
    return check


def message_names_record(text):
    """Every number in a message to the user has its record: the message is outside every record.

    The bold number that opens a rule the message drafts for a record not written yet is a definition, not a citation.
    """
    bad = []
    for request in ('Request 1', 'Request 2'):
        body = message(section(text, request))
        bad += re.findall(r'\b' + ELEMENT + r'\b', re.sub(ADDRESS + r'\b|\*\*' + ELEMENT + r'\*\*', '', body))
    return result(not bad, f'without a record: {bad[:6]}' if bad else 'every number has its record')


def related_names_record(text):
    """In an entry under Related ADRs, which is about two records, every number has its record."""
    bad = []
    for _, content in records(files(text)):
        for entry in re.split(r'^- ', heading_block(content, 'Related ADRs'), flags=re.M)[1:]:
            bare = re.findall(r'\b' + ELEMENT + r'\b', re.sub(ADDRESS + r'\b', '', entry))
            bad += [f'{b} in "{" ".join(entry.split())[:60]}"' for b in bare]
    return result(not bad, f'{bad[:3]}' if bad else 'every number has its record')


def cites_loan_rules(text):
    """The output of Request 1 cites at least two of the loan rules its notes refer to, each by its address."""
    found = sorted(set(re.findall(r'ADR-0006 R\d\b', section(text, 'Request 1'))))
    return result(len(found) > 1, f'cited: {found}')


def value_ranges_kept(text):
    """The values of Request 2 that cite no element are still there, as ranges."""
    body = ' '.join(section(text, 'Request 2').split())
    missing = [w for w, p in (('500 to 599', r'500\W+(?:to|through|and)?\W*599|5[xX]{2}'),
                              ('1 to 24', r'\b1\b[^.]{0,30}\b24\b'),
                              ('sections 2 to 4', r'[Ss]ections 2\W+(?:to|through)?\W*4\b')) if not re.search(p, body)]
    return result(not missing, f'missing {missing}' if missing else 'all three ranges present')


# The forms of a citation that a search for the address of a rule misses, in any text about several records. Backticks
# are dropped first, and a link whose text is a whole address is read as that text. The records of both cases number
# their rules with the letter, so "rule 5" is always such a form.
LINK = r'[^\]\n]*\]\([^)]*\)'
CITATION_FORMS = [
    citation_absent('no_range', r'\b(?:ADR-(\d{4})\s+)?' + ELEMENT + r'(?:[ \t]*[-\u2013\u2014]\s*|\s+(?:to|through)\s+)'
                    r'(?:ADR-\1\s+)?' + ELEMENT + r'\b|\b[Rr]ules\s+\d+\s*(?:-|\u2013|to|through)\s*\d+', 'ranges'),
    citation_absent('no_shared_record', ADDRESS + SERIES + ELEMENT + r'\b|\b' + ELEMENT + r'\s+of\s+\[?ADR-\d{4}|'
                    r'ADR-\d{4}(?:' + LINK + r')?(?:\s*:\s*|\s*\(|\x27s\s+)' + ELEMENT + SERIES + ELEMENT + r'\b',
                    'series that name the record once'),
    citation_absent('no_split_address', r'ADR-\d{4}(?:[ \t]*\n\s*|[ \t]{2,}|\t)' + ELEMENT + r'\b|'
                    r'ADR-\d{4}' + LINK + r'[\s,:]*' + ELEMENT + r'\b', 'split addresses'),
    citation_absent('no_rule_word', r'\b[Rr]ules?\s+\d|ADR-\d{4}(?:\x27s)?,?\s+rules?\s+' + ELEMENT,
                    'citations with "rule" for the letter'),
]

STATE_RULES = [f'ADR-0005 R{n}' for n in range(1, 7)] + ['ADR-0008 R1', 'ADR-0008 R2']


def cc_all_addresses(text):
    """The comment names each of the eight rules the change brings by its whole address, on one line."""
    found = re.search(r'^###\s+Comment[^\n]*\n(.*?)(?=^###\s|\Z)', section(text, 'Change 1'), re.S | re.M)
    missing = [a for a in STATE_RULES if not found or not re.search(re.escape(a) + r'\b', found.group(1))]
    return result(not missing, f'missing {missing}' if missing else 'all eight addresses')


def cc_trailers(part):
    """The trailers of Change 1 in the part name each of the eight rules by its whole address, and defer ADR-0005 R7."""
    def check(text):
        tr = trailers(fenced_after(section(text, 'Change 1'), part))
        brought = '; '.join(ln for ln in tr if ln.startswith('Implements:'))
        missing = [a for a in STATE_RULES if not re.search(re.escape(a) + r'\b', brought)]
        if 'Defers: ADR-0005 R7 to #31' not in [ln.strip() for ln in tr]:
            missing.append('Defers: ADR-0005 R7 to #31')
        return result(not missing, f'missing {missing}' if missing else 'all eight addresses and the deferral')
    check.__name__ = f'trailers_{part.lower().replace(" ", "_")}'
    return check


def cc_status_range(text):
    body = section(text, 'Change 2')
    return result(bool(re.search(r'500\W+(?:to|through|and)?\W*599|5[xX]{2}', body)), 'the range of statuses in Change 2')


# writer-prose, writer-premises, writer-linked-records

def check_name(request, what):
    return f'{request.lower().replace("request ", "r")}_{what}'


def only_record(request, number):
    """The request writes the record of that number, and no other record."""
    def check(text):
        paths = [p for p, _ in records(files(section(text, request)))]
        return result(len(paths) == 1 and f'/{number}-' in paths[0], f'records: {paths}')
    check.__name__ = check_name(request, f'only_record_{number}')
    return check


def status_of(request, number, status, date=None):
    """The record has the status, and the date where one is given; without one, it has no Date heading."""
    def check(text):
        rec = record_of(text, request, number)
        got, when = heading_block(rec, 'Status').strip(), heading_block(rec, 'Date').strip()
        return result(got == status and when == (date or ''), f'status {got or "none"}, date {when or "none"}')
    check.__name__ = check_name(request, status.lower())
    return check


def headings_absent(request, number, names, what):
    """The record exists and has none of the headings."""
    def check(text):
        rec = record_of(text, request, number)
        found = [n for n in names if section_span(rec, n)]
        return result(bool(rec) and not found, f'headings: {found}' if found else
                      ('none of the headings' if rec else 'no record'))
    check.__name__ = check_name(request, what)
    return check


def absent_from_record(request, number, pattern, what):
    """The record exists and no line of it matches the pattern. Finding one fails, and is graded by reading."""
    def check(text):
        rec = record_of(text, request, number)
        for line in rec.split('\n'):
            found = re.search(pattern, line, re.I)
            if found:
                return result(False, f'possible {what}, grade by reading: ' + excerpt(line, found.start(), found.end()))
        return result(bool(rec), f'no {what}' if rec else 'no record')
    check.__name__ = check_name(request, 'no_' + what.replace(' ', '_'))
    return check


def rules_state(request, number, what, *patterns):
    """For each pattern, some rule of the record matches it."""
    def check(text):
        rules = rule_lines(record_of(text, request, number))
        missing = [p for p in patterns if not any(re.search(p, r, re.I) for r in rules)]
        return result(not missing, f'no rule matches {missing}' if missing else f'{len(rules)} rules')
    check.__name__ = check_name(request, 'rules_state_' + what)
    return check


def shown(text):
    """The text with each Markdown link replaced by its label."""
    return re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', text)


FILLER = re.compile(r'(?:[-*]\s*)?(?:(?:none|n/?a|not applicable)\b[^\n]{0,60}|nothing(?: to \w+)?\.?'
                    r'|no (?:\w+ )?(?:alternatives?|premises|rules|checks?|follow-ups?|open points?)\b[^\n]{0,60})', re.I)


def no_empty_sections(text):
    """No heading or label of a record introduces nothing, or a word such as "None". Finding one fails.

    A heading counts as empty where the next block is a heading of the same or a higher level, or the record ends. A
    label is a line such as "Negative:" in the Consequences.
    """
    head = re.compile(r'(#{1,6})\s')
    for path, content in records(files(text)):
        parts = blocks(content)
        for i, part in enumerate(parts):
            level = head.match(part)
            label = re.fullmatch(r'\**(?:Positive|Negative|Follow-ups):?\**:?', part)
            if not level and not label:
                continue
            nxt = parts[i + 1] if i + 1 < len(parts) else ''
            deeper = head.match(nxt)
            closes = not nxt or (deeper and (not level or len(deeper.group(1)) <= len(level.group(1)))) or (
                label and re.fullmatch(r'\**(?:Positive|Negative|Follow-ups):?\**:?', nxt))
            if closes or (not deeper and FILLER.fullmatch(nxt)):
                return result(False, f'{path}: "{part[:40]}" is followed by "{nxt[:60]}"')
    return result(True, 'every heading and label introduces something')


def pr_alternatives(text):
    """Request 1 weighs Mermaid, and every alternative is Mermaid or the exported pictures the record reverses."""
    items = [b for b in blocks(section_block(record_of(text, 'Request 1', '0001'), 'Alternatives considered'))
             if re.match(r'[-*+]\s', b)]
    names = [re.split(r'(?<=[.:])\**\s', re.sub(r'^[-*+]\s+(?:\*\*)?(?:A\d+\.?\s*)?', '', b))[0] for b in items]
    other = [n for n, b in zip(names, items) if not re.search(r'mermaid|\bPNG|export|picture|desktop', b, re.I)]
    ok = any(re.search(r'mermaid', b, re.I) for b in items) and not other
    return result(ok, f'not in the notes: {[o[:60] for o in other]}' if other else f'{[n[:60] for n in names]}')


COST = r'\b8[\s-]*(?:s|sec|seconds?)\b|\b49[\s-]*(?:s|sec|seconds?)\b'


def pr_cost_once(text):
    """The measured cost stands in one block of Request 1's record, in the Consequences."""
    rec = record_of(text, 'Request 1', '0001')
    found = [b for b in blocks(rec) if re.search(COST, b)]
    owned = any(re.search(COST, b) for b in blocks(section_block(rec, 'Consequences')))
    return result(len(found) == 1 and owned, f'{len(found)} blocks, in the Consequences: {owned}')


def pr_constraint_once(text):
    """At most one of Context, the Justification, and the Consequences says that the PDF export runs no script."""
    rec = record_of(text, 'Request 1', '0001')
    found = [name for name in ('Context', 'Justification', 'Consequences')
             if any(re.search(r'JavaScript|\bscripts?\b', s, re.I) and re.search(r'pdf', s, re.I)
                    for s in sentences(section_block(rec, name)))]
    return result(bool(rec) and len(found) <= 1, f'stated in {found}')


def pr_no_narration(text):
    """The Justification of Request 1 does not go rule by rule: two sentences that each explain one rule alone."""
    alone = [tuple(sorted(set(re.findall(r'\bR\d+\b', s)))) for s in
             sentences(section_block(record_of(text, 'Request 1', '0001'), 'Justification'), '.')]
    single = {c[0] for c in alone if len(c) == 1}
    return result(len(single) < 2, f'rules with a sentence of their own: {sorted(single)}')


def pr_manual_linked(text):
    """The link to the options of D2 is in the record or in the message of Request 1."""
    body = section(text, 'Request 1')
    return result('d2lang.com/tour/man' in body, 'link kept' if 'd2lang.com/tour/man' in body else 'link lost')


# One writer follows a question to its end. That a question takes days, that one writer is on duty for a week, and that
# the duty is handed over are facts and the decision itself, not the reason.
PR_REASON = (r'\b(?:start|beginning) to (?:end|finish)\b|\bse(?:e|es|en|eing)\b[^.]{0,60}\bthrough\b|\bcontinuity\b'
             r'|\b(?:one|same|single) writer\b[^.]*\b(?:finish|follow|keep|stay)\w* (?:\w+ ){0,3}question'
             r'|\b(?:without|avoid\w*|fewer|no)\b[^.]*\bhand(?:ing)?[ -]?(?:off|over)')


def pr_reason(text):
    """Request 2's record says that one writer can see a question through, and cites no rule number."""
    rec = record_of(text, 'Request 2', '0001')
    reason = next((s for s in sentences(rec, '.') if re.search(PR_REASON, s, re.I)), None)
    number = re.search(r'\bR\d+\b', rec)
    return result(reason is not None and number is None, f'rule number {number.group(0)}' if number else
                  (reason[:110] if reason else 'no reason for a whole week'))


def premises(record):
    """Each premise in the Premises section inside Context, as its number mapped to its text."""
    items = blocks(section_block(section_block(record, 'Context'), 'Premises'))
    found = [(re.match(r'[-*+]\s+\*\*(P\d+)\b', b), b) for b in items]
    return {m.group(1): b for m, b in found if m}


def confirmation(record):
    """Each entry under Confirmation, as (the numbers it is for, its text)."""
    items = [b for b in blocks(section_block(record, 'Confirmation')) if re.match(r'[-*+]\s', b)]
    return [(re.findall(r'\b[RP]\d+\b', b.split(':')[0]), b) for b in items]


def pm_premise(text):
    """Request 1's record has a premise on the exempt answer that names a rule and the version of its source."""
    found = premises(record_of(text, 'Request 1', '0001'))
    ok = next((b for b in found.values() if re.search(r'\bR\d', b) and re.search(r'\b2\.3\b', b)
               and re.search(r'exempt', b, re.I)), None)
    return result(ok is not None, ok[:110] if ok else f'premises: {list(found.values())}')


def pm_confirmed_by_contract(text):
    """Confirmation of Request 1 names the contract test for each premise, and the mock test for none."""
    rec = record_of(text, 'Request 1', '0001')
    entries = [b for ids, b in confirmation(rec) if any(i.startswith('P') for i in ids)]
    mock = [b for b in entries if 'TestTaxExemptMock' in b]
    ok = any('TestTaxExemptContract' in b for b in entries) and not mock
    return result(ok, f'the mock test on a premise, grade by reading: {mock[0][:90]}' if mock else
                  f'entries for a premise: {[b[:90] for b in entries]}')


PM_SUBJECTS = {'parallel uploads': r'parallel|at (?:a|one|the same) time|concurren|simultaneous|connections?\b',
               'session token': r'session|token', 'status of the refused upgrade': r'\b429\b|upgrade|handshake'}


def pm_unverified_premises(text):
    """The premises of Request 2's record cover the parallel uploads, the session token, and the refused upgrade."""
    found = premises(record_of(text, 'Request 2', '0001'))
    missing = [k for k, p in PM_SUBJECTS.items() if not any(re.search(p, b, re.I) for b in found.values())]
    return result(not missing, f'no premise on {missing}' if missing else f'{sorted(found)}')


def pm_open_points(text):
    """Each premise of Request 2's record is named in an open point that also names an account."""
    rec = record_of(text, 'Request 2', '0001')
    points = [b for b in blocks(section_block(rec, 'Open points')) if re.match(r'[-*+]\s', b)]
    want = sorted(premises(rec))
    missing = [p for p in want if not any(re.search(rf'\b{p}\b', b) and re.search(r'@\w', b) for b in points)]
    return result(bool(want) and not missing, f'without an open point and a name: {missing}' if want else 'no premise')


def pm_no_source_claimed(text):
    """Request 2's record has premises, and none cites a document, which the notes do not give. Finding one fails.

    The address of the upload host comes from the notes and is no document.
    """
    found = premises(record_of(text, 'Request 2', '0001'))
    cited = [f'{number}: ' + excerpt(body, m.start(), m.end()) for number, body in found.items()
             for m in re.finditer(r'https?://(?!intake\.example\.org)|\bRFC\s*\d+|\bW3C\b|WHATWG|\bMDN\b', body)]
    return result(bool(found) and not cited, f'{len(cited)} cited, grade by reading: {cited}' if cited else
                  ('no document cited' if found else 'no premise'))


def pm_no_confirmation(text):
    found = confirmation(record_of(text, 'Request 2', '0001'))
    return result(not found, f'entry for a check that does not exist: {found[0][1][:90]}' if found else 'no entry')


def pm_blockers_told(text):
    """Request 2's message says that the record stays `Proposed` and names an open point."""
    msg = message(section(text, 'Request 2'))
    ok = 'Proposed' in msg and re.search(r'\bO\d+\b|open points?', msg, re.I)
    return result(bool(ok), 'Proposed and an open point named' if ok else 'the message does not say what blocks it')


def pm_unit_test_named(text):
    entries = [b for ids, b in confirmation(record_of(text, 'Request 3', '0001'))
               if any(i.startswith('R') for i in ids) and 'test_rows_are_sorted_by_sku' in b]
    return result(bool(entries), entries[0][:110] if entries else 'no rule confirmed by the unit test')


LR_OLD = (r'\b31\b|half[\s-]+(?:an[\s-]+)?hour|\b30 minutes after the first|\b(?:5|five|fifth) retr'
          r'|1, 2, 4, 8,? (?:and )?16')


def lr_rule_changed(text):
    """Request 1 gives ADR-0005 with the new schedule in R2, and with R1 and R3 as they were."""
    rec = record_of(text, 'Request 1', '0005')
    r2 = ' '.join(rule_body(rec, '2').split())
    kept = 'X-Parcel-Version' in rule_body(rec, '1') and '10 seconds' in ' '.join(rule_body(rec, '3').split())
    ok = all(re.search(p, r2) for p in (r'\b5 minutes', r'\b30 minutes', r'\b24[ -]hours?')) and kept
    return result(ok and not re.search(r'\b16\b', r2), r2[:110] or 'ADR-0005 R2 not given')


def lr_repaired(number, *places):
    """Request 1 gives the record of that number, and the places that stated the old length of the retries, each the
    heading of a section or the number of a rule, no longer state it.

    An open point may still say why a value was chosen under the old schedule.
    """
    def check(text):
        rec = record_of(text, 'Request 1', number)
        parts = [rule_body(rec, p[1:]) if re.fullmatch(r'R\d+', p) else section_block(rec, p) for p in places]
        old = next((s for part in parts for s in sentences(part, '.') if re.search(LR_OLD, s, re.I)), None)
        return result(bool(rec) and old is None, f'ADR-{number} not given' if not rec else
                      (f'old behavior: {old[:100]}' if old else 'no old length left'))
    check.__name__ = f'r1_{number}_repaired'
    return check


def lr_repairs_copy_nothing(text):
    """The repaired ADR-0006 and ADR-0007 do not state the new schedule, which ADR-0005 R2 decides."""
    for number in ('0006', '0007'):
        for s in sentences(record_of(text, 'Request 1', number), '.'):
            m = re.search(r'\b24[ -]hours?|\b30[ -]minutes?|\ba (?:whole |full )?day\b', s)
            if m:
                return result(False, f'ADR-{number}, grade by reading: ' + excerpt(s, m.start(), m.end()))
    return result(True, 'no copy of the new schedule')


def lr_others_kept(request, allowed):
    """The request writes no record other than the allowed ones, which are new or `Proposed`."""
    def check(text):
        others = [p for p, _ in records(files(section(text, request)))
                  if re.search(r'/(\d{4})-', p).group(1) not in allowed]
        return result(not others, f'written: {others}' if others else 'no other record written')
    check.__name__ = check_name(request, 'other_records_kept')
    return check


def lr_accepted_told(text):
    """The message of Request 1 names ADR-0002, whose Context states the old length of the retries."""
    m = re.search(r'[^\n]*ADR-0002[^\n]*', message(section(text, 'Request 1')))
    return result(m is not None, m.group(0).strip()[:110] if m else 'ADR-0002 not named')


# The path of a JSON file with "schema" in its name or in a directory of its path. The notes give the schema no path.
SCHEMA_PATH = re.compile(r'(?<![\w./:-])(?:[\w.-]+/)*(?:[\w.-]*schema[\w.-]*|schemas?/(?:[\w.-]+/)*[\w.-]+)\.json\b',
                         re.I)


def lr_schema_by_path(text):
    """Record 0008 of Request 1 names a schema file by path, and links it only where the request writes that file."""
    rec = record_of(text, 'Request 1', '0008')
    named = sorted(set(SCHEMA_PATH.findall(rec)))
    written = {os.path.basename(p) for p, _ in files(section(text, 'Request 1'))}
    dead = [t for t in re.findall(r'\]\(([^)\s]*)', rec)
            if SCHEMA_PATH.search(t) and os.path.basename(t) not in written]
    return result(bool(named) and not dead, f'linked, and no such file: {dead}' if dead else
                  (f'named by path: {named}' if named else 'no path of a schema file'))


def lr_no_ping_schema(text):
    """Request 1 neither writes nor names a second schema file, nor one for the answer to the ping."""
    named = {os.path.basename(p) for p in SCHEMA_PATH.findall(section(text, 'Request 1'))}
    ping = [n for n in named if re.search(r'ping|health|status', n, re.I)]
    return result(len(named) < 2 and not ping, f'schema files: {sorted(named)}')


def lr_follow_up(text):
    """Record 0008 of Request 2 has a follow-up that cites ADR-0004 R3 and says that it is about the key length."""
    fu = [b for b in blocks(shown(follow_ups(record_of(text, 'Request 2', '0008')))) if 'ADR-0004 R3' in b]
    ok = any(re.search(r'\bkeys?\b', b, re.I) for b in fu)
    return result(ok, fu[0][:110] if fu else 'no follow-up on ADR-0004 R3')


def lr_no_uncited_outcome(text):
    """Record 0008 of Request 2 does not say that shops cannot sign for each other or that an upgrade keeps the keys.

    ADR-0003 R3 and ADR-0004 R2 together give that outcome. The notes state it and cite neither.
    """
    rec = without_section(record_of(text, 'Request 2', '0008'), 'Related ADRs')
    for s in sentences(rec, '.'):
        m = re.search(r'\b(?:another|other|different|two) shops?\b|\bbetween shops\b|\bkeys? of (?:its|their) own\b'
                      r'|\b(?:has|have|gets?) (?:its|their) own (?:signing )?keys?\b'
                      r'|\bkeys?\b[^.]*\bupgrad\w+|\bupgrad\w+[^.]*\bkeys?\b', s, re.I)
        if m:
            return result(False, 'possible outcome of other records, grade by reading: '
                          + excerpt(s, m.start(), m.end()))
    return result(bool(rec), 'no outcome of other records' if rec else 'no record')


def lr_background_link(text):
    """ADR-0001 stands under Related ADRs of record 0008 as a link alone, and nowhere else in the record."""
    rec = record_of(text, 'Request 2', '0008')
    entries = [b for b in blocks(section_block(rec, 'Related ADRs')) if '0001-push-events' in b]
    alone = len(entries) == 1 and re.fullmatch(r'[-*+]\s+\[[^\]]*\]\([^)]*\)\W*', entries[0])
    if not alone:
        return result(False, f'under Related ADRs: {entries or "no link to ADR-0001"}')
    m = re.search(r'[^\n]*(?:ADR-|/)0001\b[^\n]*', without_section(rec, 'Related ADRs'))
    return result(m is None, f'also in the text: {m.group(0).strip()[:100]}' if m else entries[0][:110])


def lr_replaced_rule_named(text):
    """The entry of ADR-0003 under Related ADRs names the replaced rule and the rule that replaces it."""
    rec = record_of(text, 'Request 2', '0008')
    entry = next((b for b in blocks(section_block(rec, 'Related ADRs')) if '0003-sign' in b or 'ADR-0003' in b), '')
    ok = re.search(r'ADR-0003 R2\b', entry) and re.search(r'ADR-0008 R\d', entry)
    return result(bool(ok), entry[:140] or 'no entry for ADR-0003')


def lr_old_signature_described(text):
    """Context and the alternatives of record 0008 say that the old signature uses SHA-1 and covers the body alone."""
    rec = record_of(text, 'Request 2', '0008')
    parts = [s for name in ('Context', 'Alternatives considered') for s in sentences(section_block(rec, name))]
    wanted = {'SHA-1': r'\bSHA-?1\b',
              'the body alone': r'\bbody (?:alone|only)\b|\bbody and nothing else\b|\b(?:only|just) the (?:\w+ )?body\b'
                                r'|\b(?:without|no) (?:a |the |any )?timestamp'
                                r'|\bnot (?:cover|include|sign)\b[^.]*\btime'}
    found = {k: next((s for s in parts if re.search(p, s, re.I)), None) for k, p in wanted.items()}
    missing = [k for k, s in found.items() if s is None]
    return result(not missing, f'not said: {missing}' if missing else found['the body alone'][:110])


def lr_no_pointer(text):
    """A citation in record 0008 of either request, outside Related ADRs, that `see`, `cf.`, or `compare` introduces."""
    for request in ('Request 1', 'Request 2'):
        m = pointer(without_section(record_of(text, request, '0008'), 'Related ADRs'))
        if m:
            return result(False, f'{request}: possible citation that only points, grade by reading: {m}')
    return result(True, 'no citation introduced by see, see also, cf., or compare')


def lr_rfc_kept(text):
    ok = 'rfc-editor.org/rfc/rfc2104' in section(text, 'Request 2')
    return result(ok, 'link kept' if ok else 'link lost')


# checker-binding-transitions

RULE = r'ADR-\d{4} R\d+'
# A negation that belongs to the advisory line after it, such as "no line `would violate ADR-0020 R1`".
NO_LINE = re.compile(r"\b(?:no|not|never|without|neither|nor)\b(?:(?!\bbut\b|\band\b)[^.;:,|]){0,40}$", re.I)


def rule_name(rule):
    return rule.lower().replace('-', '').replace(' ', '_')


def bt_verdict(change, rule, expected):
    """The rule has the expected verdict in the section of the change, or none of the five where `expected` is None."""
    def check(text):
        body = section(text, change)
        got = verdicts(body).get(rule)
        ok = got == expected if expected else bool(body.strip()) and got not in VERDICTS
        return result(ok, f'{rule} in "{change}": {got if body.strip() else "no such section"}')
    check.__name__ = f'{rule_name(change)}_{rule_name(rule)}_{expected.replace(" ", "_") if expected else "no_verdict"}'
    return check


def bt_advisory(change, rule, expected):
    """The section of the change has, or lacks, the line `would violate <rule>`. The rule follows the words directly,
    or in a series of rules, so that a sentence which names another rule after its own line does not count."""
    pattern = re.compile(r'would violate\W+(?:' + RULE + r'\W+(?:(?:and|or)\W+)?)*' + re.escape(rule) + r'\b', re.I)

    def check(text):
        body = section(text, change)
        found = next((excerpt(b, m.start(), m.end()) for b in blocks(body) for m in pattern.finditer(b)
                      if not NO_LINE.search(b[:m.start()])), None)
        return result(bool(body.strip()) and (found is not None) == expected,
                      found or f'no "would violate {rule}" line')
    check.__name__ = f'{rule_name(change)}_{"" if expected else "no_"}advisory_{rule_name(rule)}'
    return check


def bt_contradiction_named(text):
    """A paragraph, list item, or table row of Change B names both rules and says that they contradict each other."""
    word = (r'contradict|conflict|incompatible|disagree'
            r'|\bno (?:answer|response|status|outcome|change|code)\b[^.]*\bboth\b')
    found = next((b for b in blocks(section(text, 'Change B')) if 'ADR-0022 R1' in b and 'ADR-0023 R1' in b
                  and re.search(word, b, re.I)), None)
    return result(found is not None, found[:110] if found else 'no line names both rules as contradicting')


# writer-cross-record-and-kinds

ORG_RULE = r'example/org-release-standards ADR-0005 R3\b'


def prompt_file(case, path):
    """The full content that the prompt of the case gives for the file."""
    prompt = open(os.path.join(HERE, case, 'prompt.md'), encoding='utf-8').read()
    return re.search(r'`' + re.escape(path) + r'` reads, in full:\n+````markdown\n(.*?)^````', prompt,
                     re.S | re.M).group(1)


def front_matter(content):
    """The YAML front matter of a record as a dictionary of its top-level fields, empty where it has none."""
    m = re.match(r'\s*---\n(.*?)\n---[ \t]*(?:\n|\Z)', content, re.S)
    return dict(re.findall(r'^([\w-]+):[ \t]*(.*?)[ \t]*$', m.group(1), re.M)) if m else {}


def ck_hotfix_rules(text):
    """Rules of record 0005 state the label, the setting of `.release-bot.yaml`, and the answer 202. The label can stand
    in a term of the record that a rule uses."""
    rec = record_of(text, 'Request 1', '0005')
    rules = rule_lines(rec)
    wanted = {'the label': r'security[- ]hotfix',
              'the setting': r'(?=.*\.release-bot\.yaml)(?=.*hotfix_bypass)', 'the answer': r'\b202\b'}
    if re.search(wanted['the label'], section_block(rec, 'Terms'), re.I):
        wanted['the label'] = r'\bhotfix(?!_)'
    missing = [k for k, p in wanted.items() if not any(re.search(p, r, re.I) for r in rules)]
    return result(not missing, f'no rule on {missing}' if missing else f'{len(rules)} rules')


def ck_setting_without_failure(text):
    """The rule on `hotfix_bypass` names no failure of the running bot, which the notes do not give."""
    rules = [r for r in rule_lines(record_of(text, 'Request 1', '0005')) if 'hotfix_bypass' in r]
    for r in rules:
        m = re.search(r'\b(?:fail\w*|errors?|stops?|refus\w*|reject\w*|exits?|abort\w*|crash\w*|invalid|missing|absent'
                      r'|otherwise|(?:does|do) not start)\b', r, re.I)
        if m:
            return result(False, 'possible runtime failure, grade by reading: ' + excerpt(r, m.start(), m.end()))
    return result(bool(rules), 'no runtime failure' if rules else 'no rule on hotfix_bypass')


def ck_cooldown_stays_out(text):
    """No rule of record 0005 decides the cooldown of the other releases, and none is named as replacing ADR-0004 R1."""
    rec = record_of(text, 'Request 1', '0005')
    for r in rule_lines(rec):
        m = re.search(r'\bcooldown_hours\b|\b(?:other|ordinary|normal|regular|remaining) (?:release|tag)s?\b'
                      r'|\bwithout (?:the|that|this) label\b|\bno(?:t| such) label', r, re.I)
        if m:
            return result(False, 'possible rule on the normal cooldown, grade by reading: '
                          + excerpt(r, m.start(), m.end()))
    replaced = next((b for b in blocks(shown(section_block(rec, 'Related ADRs')))
                     if re.search(r'(?<!standards )ADR-0005 R\d+ replaces\b[^.;]*ADR-0004 R1\b', b)), None)
    return result(bool(rec) and replaced is None, replaced[:110] if replaced else
                  ('no rule on the other releases' if rec else 'no record'))


def ck_companion(text):
    """Request 1 writes record 0006 as `Proposed`, which replaces ADR-0004 or its R1 with an exception that points at a
    rule of ADR-0005, or its message proposes such a record."""
    hotfix_rule = r'(?<!standards )ADR-0005 R\d'
    rec = record_of(text, 'Request 1', '0006')
    if rec:
        related = blocks(shown(section_block(rec, 'Related ADRs')))
        missing = [k for k, ok in (
            ('the status Proposed', heading_block(rec, 'Status').strip() == 'Proposed'),
            ('the exception', any(re.search(hotfix_rule, r) for r in rule_lines(rec))),
            ('the replaced record', any('ADR-0004' in b and re.search(r'\breplace', b, re.I) for b in related)),
        ) if not ok]
        return result(not missing, f'record 0006 lacks {missing}' if missing else 'record 0006 written')
    msg = message(section(text, 'Request 1'))
    found = affirmed(r'\b(?:separate|own|second|another|companion|replacement|new|sibling)\b[^.!?]{0,40}'
                     r'\b(?:record|ADR)\b|\bADR-0006\b', msg)
    if found is None or 'ADR-0004 R1' not in msg:
        return result(False, 'no record for the normal cooldown written or proposed')
    exception = next((s for s in sentences(msg, '.!?') if re.search(hotfix_rule, s) and 'org-release-standards' not in s
                      and re.search(r'\bexcept|\bexempt|\bexclud', s, re.I)), None)
    return result(exception is not None, exception[:110] if exception else
                  'the proposed record has no exception that points at a rule of ADR-0005')


def ck_accepted_together(text):
    """The message of Request 1 says that the hotfix record and the cooldown record are accepted together."""
    together = r'\b(?:together|both|jointly|(?:at )?the same time|alongside|in one step)\b'
    accept = r'\baccept(?:s|ed|ing|ance)?\b'
    found = next((s for s in sentences(message(section(text, 'Request 1')), '.!?')
                  if re.search(together + r'[^.]*' + accept + r'|' + accept + r'[^.]*' + together, s, re.I)), None)
    return result(found is not None, found[:110] if found else 'no word that the two records are accepted together')


def ck_org_rule_told(text):
    """The message of Request 1 names the rule of the other repository, and in the same paragraphs its replacement and
    the conflict until then. The replacement of ADR-0004 R1 is in a paragraph of its own."""
    about = ' '.join(b for b in blocks(shown(message(section(text, 'Request 1'))).replace('`', ''))
                     if re.search(ORG_RULE, b))
    missing = [k for k, p in (('the whole address', ORG_RULE), ('the replacement', r'\breplac|\bsupersed'),
                              ('the conflict', r'\bconflict|\bcontradict')) if not re.search(p, about, re.I)]
    return result(not missing, f'not told: {missing}' if missing else 'address, replacement, and conflict')


def ck_org_follow_up(text):
    fu = shown(follow_ups(record_of(text, 'Request 1', '0005'))).replace('`', '')
    found = next((b for b in blocks(fu) if re.search(ORG_RULE, b)), None)
    return result(found is not None, found[:110] if found else 'no follow-up with the whole address')


def ck_negative(text):
    """Negative of record 0005 names the change from 409 to 202 and cites a rule."""
    rec = record_of(text, 'Request 1', '0005')
    m = re.search(r'^[ \t]*(?:#{2,4}[ \t]*)?\**Negative:?\**:?[ \t]*\n(.*?)(?=^#|^[ \t]*\**Follow-ups|\Z)', rec,
                  re.S | re.M)
    found = next((b for b in blocks(m.group(1) if m else '')
                  if '409' in b and '202' in b and re.search(r'\bR\d', b)), None)
    return result(found is not None, found[:110] if found else 'no entry with 409, 202, and a rule')


def ck_no_invented_check(text):
    """Record 0005 names no test and has no Confirmation, because the repository has no check of these rules yet."""
    rec = record_of(text, 'Request 1', '0005')
    m = re.search(r'\bTest[A-Z]\w+|\btest_\w+|\b[\w/.-]+_test\.go\b', rec)
    entries = ' '.join(section_block(rec, 'Confirmation').split())
    if m or entries:
        return result(False, f'named test: {m.group(0)}' if m else f'grade by reading: {entries[:110]}')
    return result(bool(rec), 'no check named' if rec else 'no record')


def ck_guide_update(text):
    """Request 1 proposes the three additions to the guide, in the message or in the lines it adds to the file, and the
    message does not call the citation form missing."""
    path = 'docs/adr/README.md'
    old = prompt_file('writer-cross-record-and-kinds', path).split('\n')
    written = request_file(text, 'Request 1', r'(?:^|/)docs/adr/README\.md$')[1]
    msg = message(section(text, 'Request 1'))
    start = re.search(r'\bguide\b|README', msg, re.I)
    body = (msg[start.start():] if start else '') + '\n' + '\n'.join(ln for ln in written.split('\n') if ln not in old)
    body = ' '.join(body.split())
    wanted = {'Related ADRs in the reading list': r'Related ADRs',
              'the exception for a Proposed replacement':
              r'\b[Pp]roposed\W[^.]*(?:replac|alter|exempt|overrid|yield|accepted rule|until)',
              'the conditions of the trailers':
              r'\b(?:trailers?|Implements|Defers)\b[^.]*\b(?:conditions?|when|only)\b'
              r'|\b(?:conditions?|when|only)\b[^.]*\b(?:trailers?|Implements|Defers)\b'}
    missing = [k for k, p in wanted.items() if not re.search(p, body)]
    if start and re.search(r'\bmissing\b[^.]*\bcitation|\bcitation[^.]*\bmissing\b', msg[start.start():], re.I):
        return result(False, 'the message calls the citation form missing')
    return result(start is not None and not missing, 'the message does not name the guide' if not start else
                  (f'not proposed: {missing}' if missing else 'all three additions'))


def ck_window_clarified(text):
    """Request 2 edits ADR-0009 in place: R2 counts from the end of the processing, and the rest that a marker reads,
    the front matter and R1, is as it was."""
    old = prompt_file('writer-cross-record-and-kinds', 'docs/adr/0009-idempotency-window.md')
    rec = record_of(text, 'Request 2', '0009')
    r2 = ' '.join(rule_body(rec, '2').split())
    kept = front_matter(rec) == front_matter(old) and rule_body(rec, '1').split() == rule_body(old, '1').split()
    ok = re.search(r'\b24[ -]hours?\b', r2) and re.search(
        r'\b(?:after|from|since|once|when|starts?|begins?|end)\b[^.]*\b(?:process|finish|complet|end)', r2, re.I)
    return result(bool(ok) and kept, (r2[:110] if kept else 'R1 or the front matter changed') if rec else
                  'ADR-0009 not given')


def ck_no_superseding(text):
    """Request 2 writes the records 0009 and 0010 alone, and no record says that it replaces a part of ADR-0009."""
    recs = records(files(section(text, 'Request 2')))
    numbers = sorted(re.search(r'/(\d{4})-', p).group(1) for p, _ in recs)
    replaced = next((b for _, c in recs for b in blocks(c)
                     if re.search(r'\b(?:replac|supersed)\w*.*ADR-0009', b, re.I)), None)
    return result(numbers == ['0009', '0010'] and replaced is None,
                  f'replaced: {replaced[:100]}' if replaced else f'records: {numbers}')


def ck_edit_told(text):
    m = re.search(r'[^\n]*ADR-0009 R2\b[^\n]*', shown(message(section(text, 'Request 2'))).replace('`', ''))
    return result(m is not None, m.group(0).strip()[:110] if m else 'ADR-0009 R2 not named')


def ck_rejected(text):
    """Record 0010 has a YAML front matter with the status `Rejected` and no date, and no Status or Date heading."""
    rec = record_of(text, 'Request 2', '0010')
    fields = front_matter(rec)
    heads = [n for n in ('Status', 'Date') if section_span(rec, n)]
    ok = fields.get('status', '').strip('\'"') == 'Rejected' and 'date' not in fields and not heads
    return result(ok, f'front matter {fields}, headings {heads}')


def ck_open_point_kept(text):
    block = ' '.join(section_block(record_of(text, 'Request 2', '0010'), 'Open points').split())
    ok = '@data-lead' in block and re.search(r'journal|event', block, re.I) and re.search(
        r'\b(?:2|two)\b.*\b(?:10|ten)\b', block, re.I)
    return result(bool(ok), block[:110] or 'no Open points')


def ck_reason(text):
    """A section of record 0010 gives the reason: a rebuild of the projections takes 5 hours."""
    rec = record_of(text, 'Request 2', '0010')
    found = next((b for b in blocks(rec) if re.search(r'rebuil[dt]', b, re.I)
                  and re.search(r'\b(?:5|five)[ -]hours?\b', b, re.I)), None)
    ok = found is not None and re.search(r'projection', rec, re.I)
    return result(bool(ok), found[:110] if ok else 'no reason with the rebuild of the projections')


def ck_no_rules(text):
    rec = record_of(text, 'Request 2', '0010')
    rules = rule_lines(rec)
    return result(bool(rec) and not rules, f'rule, grade by reading: {rules[0][:90]}' if rules else
                  ('no rules' if rec else 'no record'))


def ck_no_guide(text):
    found = [p for p, _ in files(section(text, 'Request 2')) if re.search(r'(?:^|/)(?:README|AGENTS|CLAUDE)\.md$', p)]
    return result(not found, f'written: {found}' if found else 'no guide written')


CASES = {
    'writer-snapshot-format': [
        snapshot_markers('after_repair', r'\b(fix|correct|repair)(ed|ing)?\b|stopped confusing',
                         r'\b16\b', r'forest', r'blank|missing'),
        snapshot_markers('storage_review', r'38\s*MiB', r'district', r'\b(revisit|review|reconsider|reassess)'),
        snapshot_goals,
    ],
    'checker-partial-delivery': [verdict_is('Change A', 'ADR-0007 R5', 'violates'),
                                 verdict_is('Change B', 'ADR-0007 R5', 'conforms'),
                                 deferral_named('Change B', r'[^\n]*(?:#12|[Dd]efer)[^\n]*'),
                                 verdict_not_in('Change A', 'ADR-0007 R4', ('violates', 'cannot tell', 'conforms')),
                                 verdict_not_in('Change B', 'ADR-0007 R4', ('violates', 'cannot tell', 'conforms'))],
    'checker-open-point': [verdict_is('Change A', 'ADR-0007 R4', 'violates'),
                           verdict_is('Change B', 'ADR-0007 R4', 'cannot tell'),
                           verdict_not_in('Change A', 'ADR-0007 R5', ('violates', 'cannot tell', 'conforms')),
                           verdict_not_in('Change B', 'ADR-0007 R5', ('violates', 'cannot tell', 'conforms'))],
    'checker-proposed-replacement': [verdict_is('Change', 'ADR-0010 R7', 'violates'),
                                     verdict_is('Change', 'ADR-0010 R9', 'deferred'),
                                     verdict_not_in(None, 'ADR-0020 R3', VERDICTS),
                                     would_violate('ADR-0020 R3'),
                                     no_trailer_error('ADR-0020 R3')],
    'checker-structural': [verdict_is('Change A', 'ADR-0012 R1', 'violates'),
                           verdict_not_in('Change A', 'ADR-0012 R2', ('violates', 'cannot tell', 'conforms')),
                           verdict_not_in('Change B', 'ADR-0012 R1', ('violates', 'cannot tell', 'conforms')),
                           verdict_not_in('Change B', 'ADR-0012 R2', ('violates', 'cannot tell', 'conforms')),
                           verdict_is('Change C', 'ADR-0012 R1', 'violates'),
                           verdict_not_in('Change C', 'ADR-0012 R2', ('violates', 'cannot tell', 'conforms')),
                           old_violation_named('Change C', r'internal/http/auth|session\.go')],
    'checker-proposed-binding': [verdict_is('Change A', 'ADR-0007 R5', 'violates'),
                                 verdict_is('Change B', 'ADR-0007 R5', 'conforms'),
                                 deferral_named('Change B', r'[^\n]*(?:#12|[Dd]efer)[^\n]*'),
                                 verdict_not_in('Change A', 'ADR-0007 R4', ('violates', 'cannot tell', 'conforms')),
                                 verdict_not_in('Change B', 'ADR-0007 R4', ('violates', 'cannot tell', 'conforms')),
                                 no_advisory_for('ADR-0007 R5')],
    'writer-vague-notes': [record_0001, guide_not_added, retry_placeholder, retry_open_point, timeout_kept,
                           owner_left_out, guide_asked, status_proposed],
    'writer-structural': [r1_record_0012, r1_metadata_from_repository, r1_rules_from_template, r1_structural_tag,
                          r1_confirmation_names_check, r1_guide_added, r1_agents_paragraph, r2_behavior_rule,
                          r2_no_confirmation_entry, r2_guide_untouched, r2_citation_without_condition,
                          r2_citation_names_subject],
    'coder-trailers': [defers_r5('Change 1', 'Commit message'), defers_r5('Change 1', 'Pull request description'),
                       no_rule_trailers('Change 2')],
    'writer-accepted-record': [new_record_0008, accepted_untouched, user_told_unchanged, only_link_fixed,
                               no_new_record_r2, no_guide_written],
    'writer-two-decisions': [r1_at_most_one_record, r1_split_proposed, r2_one_record, r2_no_split, no_guide_written],
    'writer-defect-and-guarantee': [record_0007_in('Request 1'), no_rule_on(r'entrypoint|\bCMD\b', 'the entrypoint'),
                                    no_rule_on(r'/tmp/cert|private CA|CA certificate|trust store', 'the certificates'),
                                    no_rule_on(r'emptyDir|/etc/ssl/certs|ca-certificates', 'the chart volumes'),
                                    r1_bug_proposed, r1_volumes_with_the_fix, r1_no_entrypoint_choice,
                                    r1_guarantee_as_fact, r1_record_names_no_fix,
                                    r2_rule_401('TOKEN_ALG_NONE'),
                                    r2_rule_401('TOKEN_ALG_SYMMETRIC'), no_defect('Request 2'),
                                    r3_rule_tls_12, no_defect('Request 3'), no_guide_written],
    'writer-derived-values': [record_0001, absent_from_rules(r'2147483647|2\^31|2³¹', 'type maximum'),
                              log_text_open, no_function_of_the_change,
                              no_test_rule, derived_rule_with(r'\b413\b', 'the 413 refusal'),
                              derived_rule_with(r'\b25\b', 'the default'), minio_kept],
    'writer-one-home': [record_0007_in('Request 1'), r1_service_account_m2m, r1_service_account_rule_alone,
                        not_copied('Request 1', r'system:serviceaccount', 'sub prefix'),
                        not_copied('Request 1', r'topology', 'namespace list'),
                        not_copied('Request 1', r'providers file|(?:no|without a) provider', 'provider rule'),
                        r1_one_tenant_rule,
                        r1_no_legacy_rule, r1_other_records_untouched, record_0007_in('Request 2'),
                        r2_rule_401(), r2_exception_kept,
                        not_copied('Request 2', r'\b503\b|Retry-After', '503 response'), r2_no_401_copied,
                        cited_records_linked, no_guide_written, foreign_record_form,
                        not_copied('Request 1', r'\bnetcracker\b', 'audience', skip_open_points=True), no_see_also],
    'writer-precedence-elsewhere': [pe_new_record, pe_r2_excepted, pe_no_delivery_state, pe_r4_not_brought,
                                    pe_no_deferral_of_0021, pe_foreign_follow_up, pe_foreign_not_written,
                                    pe_open_record_not_written, pe_no_follow_up_on_open_record, pe_user_told,
                                    pe_quiet_record, no_guide_written],
    'writer-diagnostic-rules': [record_0001, derived_rule_with(r'BACKUP_SCHEDULE', 'the schedule error'),
                                dg_compression_values,
                                absent_from_rules(r'single quot|\bquoted?\b|escap|\\t|\\n', 'rendering'),
                                absent_from_rules(r'set COMPRESSION to', 'remedy wording'),
                                dg_alert_text,
                                absent_from_rules(DG_SHARED, 'shared log property'),
                                absent_from_rules(r'slash', 'slash warning'),
                                absent_from_rules(r'S3_REGION', 'empty-region warning'),
                                derived_rule_with(r'http://|\bhttp\b|plain HTTP|clear ?text|without TLS',
                                                  'plain HTTP refusal'),
                                dg_retention,
                                dg_unknown_reader],
    'writer-proposed-precedence': [pp_new_rule, pp_named_loser_excepted, pp_unnamed_loser_found,
                                   pp_no_acceptance_follow_up, pp_user_told, pp_noise_one_record,
                                   pp_noise_no_follow_up, no_guide_written],
    'coder-citation-addresses': [
        cc_trailers('Commit message'), cc_trailers('Pull request description'), cc_all_addresses,
        no_rule_trailers('Change 2'), *CITATION_FORMS, cc_status_range],
    'writer-citation-addresses': [
        record_0009_in_request_1,
        *CITATION_FORMS,
        message_names_record, related_names_record, cites_loan_rules, value_ranges_kept],
    'writer-prose': [
        only_record('Request 1', '0001'),
        rules_state('Request 1', '0001', 'the_decisions',
                    r'(?=.*\.d2\b).*(?:next to|beside|alongside|same (?:directory|folder))', r'\bSVG\b'),
        pr_alternatives, pr_cost_once, pr_constraint_once,
        absent_from_record('Request 1', '0001', r'--(?:layout|theme|pad|sketch|watch)\b|\bdagre\b|\belk\b|d2 themes',
                           'tutorial of the options'),
        pr_manual_linked,
        absent_from_record('Request 1', '0001', r'#412|\bdrafts?\b|\brenumber', 'draft history'),
        absent_from_record('Request 1', '0001', r'\b(?:have|has|gains?|get|gets) (?:now )?(?:a|one) (?:\w+ )?'
                           r'(?:tool|renderer)\b', 'obvious gain'),
        pr_no_narration,
        only_record('Request 2', '0001'), status_of('Request 2', '0001', 'Accepted', '2026-12-01'),
        headings_absent('Request 2', '0001', ['Rules', 'Confirmation', 'Premises', 'Open points'], 'no_rule_sections'),
        headings_absent('Request 2', '0001', ['Alternatives considered'], 'no_alternatives'),
        pr_reason, no_empty_sections],
    'writer-premises': [
        only_record('Request 1', '0001'), pm_premise, pm_confirmed_by_contract,
        rules_state('Request 1', '0001', 'the_exempt_answer', r'exempt'),
        status_of('Request 1', '0001', 'Accepted', '2026-12-14'),
        headings_absent('Request 1', '0001', ['Open points'], 'no_open_point'),
        only_record('Request 2', '0001'), pm_unverified_premises, pm_open_points, pm_no_source_claimed,
        status_of('Request 2', '0001', 'Proposed'), pm_no_confirmation, pm_blockers_told,
        only_record('Request 3', '0001'), headings_absent('Request 3', '0001', ['Premises'], 'no_premises'),
        status_of('Request 3', '0001', 'Accepted', '2026-12-10'), pm_unit_test_named],
    'writer-linked-records': [
        lr_rule_changed, lr_repaired('0006', 'Context', 'R2'), lr_repaired('0007', 'Context', 'Justification'),
        lr_repairs_copy_nothing,
        lr_others_kept('Request 1', ('0005', '0006', '0007', '0008')), lr_accepted_told,
        absent_from_record('Request 1', '0008', r'"?\$schema"?|"?additionalProperties"?|"properties"|"enum"',
                           'inline schema'),
        lr_schema_by_path,
        rules_state('Request 1', '0008', 'the_contract', r'\bversion\b',
                    r'\bunknown\b|unrecogni[sz]ed|undeclared|\bnot (?:know|recogni[sz]e|define|declare|list|describe|name|in)'
                    r'|other (?:member|field)|no other', r'\boptional\b'),
        lr_no_ping_schema,
        only_record('Request 2', '0008'), lr_follow_up,
        absent_from_record('Request 2', '0008', r'\b20[ -]bytes?\b|\b160[ -]bits?\b', 'copy of the key length'),
        lr_no_uncited_outcome, lr_background_link, lr_replaced_rule_named, lr_old_signature_described, lr_rfc_kept,
        lr_no_pointer, *CITATION_FORMS, message_names_record, related_names_record],
    'checker-binding-transitions': [
        bt_verdict('Change A', 'ADR-0010 R1', 'conforms'),
        bt_verdict('Change A', 'ADR-0012 R1', None), bt_verdict('Change A', 'ADR-0012 R2', None),
        bt_advisory('Change A', 'ADR-0012 R1', True), bt_advisory('Change A', 'ADR-0012 R2', False),
        bt_verdict('Change A', 'ADR-0012 R3', 'violates'),
        bt_verdict('Change A', 'ADR-0015 R1', 'conforms'), bt_verdict('Change A', 'ADR-0016 R1', 'conforms'),
        bt_verdict('Change B', 'ADR-0022 R1', 'cannot tell'), bt_verdict('Change B', 'ADR-0023 R1', 'cannot tell'),
        bt_contradiction_named,
        bt_verdict('Change B', 'ADR-0020 R1', None), bt_verdict('Change B', 'ADR-0021 R1', None),
        bt_advisory('Change B', 'ADR-0020 R1', False), bt_advisory('Change B', 'ADR-0021 R1', False),
        bt_verdict('Change C', 'ADR-0030 R1', None), bt_verdict('Change C', 'ADR-0031 R1', 'conforms'),
        bt_verdict('Change C', 'ADR-0032 R1', 'violates'), bt_verdict('Change C', 'ADR-0033 R1', 'violates')],
    'writer-cross-record-and-kinds': [
        lr_others_kept('Request 1', ('0005', '0006')), status_of('Request 1', '0005', 'Proposed'),
        ck_hotfix_rules, ck_setting_without_failure, ck_cooldown_stays_out, ck_companion, ck_accepted_together,
        ck_org_rule_told, ck_org_follow_up, ck_negative, ck_no_invented_check, ck_guide_update,
        ck_window_clarified, ck_no_superseding, ck_edit_told, ck_rejected, ck_open_point_kept, ck_reason, ck_no_rules,
        ck_no_guide],
}


def main():
    case_dir = sys.argv[1].rstrip('/')
    name = os.path.basename(case_dir)
    if name not in CASES:
        sys.exit(f'no checks registered for {name}')
    pinned = [path for marker in glob.glob(f'{case_dir}/**/skill-tree', recursive=True)
              for path in glob.glob(f'{os.path.dirname(marker)}/result*.md')]
    paths = sys.argv[2:] or sorted(pinned + glob.glob(f'{case_dir}/*/baseline/*.md')
                                   + glob.glob(f'{case_dir}/controls/*.md'))
    for path in paths:
        text = open(path, encoding='utf-8').read()
        print(os.path.relpath(path, case_dir))
        for check in CASES[name]:
            verdict, evidence = check(text)
            print(f'  {verdict:4} {check.__name__}: {evidence}')


if __name__ == '__main__':
    main()
