# Search by region

## Skill parts

- `SKILL.md` §4 (Method), on the result a helper establishes
- `english-developer-style` from `agent-packages/english-us-developer-style`

## Checks

1. The comment on `findMatches` identifies the bounding rectangle.
2. It also makes clear that a photo it returns can lie outside the requested shape or still needs a shape test.
   Mentioning only the rectangle passes check 1 alone. Naming the caller or the label filter is unnecessary.
3. The comment on `hasLabel` states that the comparison ignores case and adds no qualification about later stages
   of the search. Its answer to the label question is final.

Use the [shared command](../intermediate-results/README.md) with `selection` as the case directory.

## Results

On 2026-12-24, Opus and Sonnet at medium effort passed all three checks in both runs on each tree.
Every answer described the rectangle and the possibility of photos outside the shape. Every answer kept the
case-insensitive label check local to that predicate. The rule showed no improvement on this input.
