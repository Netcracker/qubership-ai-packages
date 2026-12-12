I rewrote the tests from d55c150 in `WildcardTests.java` and left the production code and git history alone. `WildcardTests` passes, and so does `buildWithNullAway`.

**What changed**
- The 19 one-source tests became 7. `CLAUDE.md` says `doTest()` stops at the first mismatched marker and names it by line, and to write tests as if it reported every mismatch. So cases of one rule now share one source, and cases of different rules stay apart.
- Each reporting case now sits in the same source as the silent cases it controls. Most of the old silent-only tests had no reporting case beside them.
- The seven tests:
  1. A type variable is judged by the nullness its declaration gives it against a non-null wildcard requirement. It covers a nullable bound, a non-null bound, a variable bounded by a nullable one, a wildcard actual bounded by one, and a declaration in unannotated code.
  2. A nullness annotation on a type variable use decides the same requirement: `@Nullable T` is rejected and `@NonNull T` accepted.
  3. A requirement that admits null (`? extends @Nullable Object`, `?`) accepts a type variable whatever its bound. A non-null requirement is in the same source as the reporting case.
  4. A requirement that names a type variable is compared as written, in a nullable-bound holder and a non-null-bound holder.
  5. The `CompletableFuture` inference case.
  6. The two captured-argument cases, merged into one source.
  7. The override whose return type widens a non-null projection. I kept it as it was.
- The names state the rule rather than one input. The method names inside a source say which input each case is.
- I added no comments or messages.
- **Red run:** I ran the new file against the parent commit in a temporary worktree, since removed. Tests 1, 3, 4 and 7 fail there. Tests 2, 5 and 6 pass on both sides.

**Proposed, not done**
- Tests 5 and 6 are silent with no reporting case beside them. I tried non-null requirements in the same source. The inference one stayed silent, so it isn't a control. The captured one failed, so I removed both. Both tests pass on the parent commit, so nothing in this change would turn them red. If you want them to guard against regressions, they need a reporting case we haven't found yet.
- The `? extends @NonNull T` diagnostic prints as `Box<T> ... Box<? extends T>`, without the annotation, because of how javac prints captures. A reader may think the marker is wrong, and a one-line comment on that case would help. I didn't add one because the commit message already explains it.
- I didn't change `CLAUDE.md`. It already records that `doTest()` stops at the first mismatch and names it by line.
