# Task

Write the pull request description for the change below, in Markdown, ready to paste into GitHub. The facts come from
the author's notes, which were checked against the build; treat every fact in them as verified, and add none that
neither they nor the diff carry.

## Repository facts

- Repository: wala/WALA, a static analysis framework for Java bytecode and related languages. Target branch: `master`.
- Merge model: the section 4 classifier over the last 40 first-parent commits of `origin/master` prints
  `merge 0 squash 40 plain 0`. Each squash commit carries the pull request title as its subject and the description as
  its body.
- No pull request template is used, and no issue was filed. The pull request has one commit.
- `RELEASE-NOTES.md` lists the changes of the next release, each under a heading of its own.
- NullAway runs in JSpecify mode on `@NullMarked` code in the `util` subproject.

## The diff

Test files changed, not shown: `util/src/test/java/com/ibm/wala/util/collections/SimpleVectorTest.java`,
`util/src/test/java/com/ibm/wala/util/graph/BasicOrderedMultiGraphTest.java`,
`util/src/test/java/com/ibm/wala/util/graph/BasicTreeTest.java`, `util/src/test/java/com/ibm/wala/util/tables/QueryTest.java`,
`util/src/test/java/com/ibm/wala/util/tables/TableTest.java`.

````diff
diff --git a/RELEASE-NOTES.md b/RELEASE-NOTES.md
index c9095aeb26..c20fc3759d 100644
--- a/RELEASE-NOTES.md
+++ b/RELEASE-NOTES.md
@@ -16,6 +16,28 @@ the `Iterable.iterator()` contract. These changes tighten the nullness
 annotations without adding runtime argument validation.
 See [#2174](https://github.com/wala/WALA/pull/2174).
 
+#### `SimpleVector` and dependent lookup APIs expose nullable results
+
+**Breaking for nullness-checked code:** `SimpleVector.get(int)` now explicitly
+returns a nullable value for an unset position. The following dependent APIs
+also declare their existing nullable results:
+
+* `BasicTree.getChild(int)` returns null for an unset child.
+* `OrderedMultiGraph.getSuccessor(T, int)`, including the
+  `BasicOrderedMultiGraph` implementation, may return null for an unassigned
+  successor position.
+* `Table.getElement(int, int)` and `getColumnHeading(int)` may return null for
+  missing cells and headings, respectively.
+* `Table.row2Map(int)`, `Query.selectStarWhereEquals`, and
+  `Query.selectStarWhere` return maps whose values may be null.
+  `Query.selectWhereEquals` returns a collection whose elements may be null.
+
+Callers must handle nullable lookup results and use nullable value or element
+types for returned maps and collections. Predicates passed to
+`Query.selectStarWhere` must accept null for missing cells. `Table.addRow` and
+`removeRow` now accept maps with nullable values. Lookup and query results at
+runtime are unchanged.
+
 #### `MultiMap.get(null)` never creates a mapping
 
 **Breaking:** `com.ibm.wala.util.collections.MultiMap.get` now explicitly
diff --git a/util/src/main/java/com/ibm/wala/util/collections/SimpleVector.java b/util/src/main/java/com/ibm/wala/util/collections/SimpleVector.java
index 1ad88d2811..bc8dd5bf80 100644
--- a/util/src/main/java/com/ibm/wala/util/collections/SimpleVector.java
+++ b/util/src/main/java/com/ibm/wala/util/collections/SimpleVector.java
@@ -13,7 +13,6 @@
 import java.util.ArrayList;
 import java.util.Arrays;
 import java.util.Iterator;
-import org.jspecify.annotations.NullUnmarked;
 import org.jspecify.annotations.Nullable;
 
 /** simple implementation of IVector */
@@ -27,15 +26,14 @@ public class SimpleVector<T> implements IVector<@Nullable T> {
 
   int maxIndex = -1;
 
-  @NullUnmarked
   @Override
   @SuppressWarnings("unchecked")
-  public T get(int x) {
+  public @Nullable T get(int x) {
     if (x < 0) {
       throw new IllegalArgumentException("illegal x: " + x);
     }
     if (x < store.length) {
-      return (T) store[x];
+      return (@Nullable T) store[x];
     } else {
       return null;
     }
diff --git a/util/src/main/java/com/ibm/wala/util/graph/BasicTree.java b/util/src/main/java/com/ibm/wala/util/graph/BasicTree.java
index 4518ef3d71..d899f13d6b 100644
--- a/util/src/main/java/com/ibm/wala/util/graph/BasicTree.java
+++ b/util/src/main/java/com/ibm/wala/util/graph/BasicTree.java
@@ -35,14 +35,15 @@ public T getRootValue() {
   }
 
   public @Nullable T getChildValue(int i) {
-    if (children.get(i) == null) {
+    BasicTree<T> child = children.get(i);
+    if (child == null) {
       return null;
     } else {
-      return children.get(i).getRootValue();
+      return child.getRootValue();
     }
   }
 
-  public BasicTree<T> getChild(int i) {
+  public @Nullable BasicTree<T> getChild(int i) {
     return children.get(i);
   }
 
diff --git a/util/src/main/java/com/ibm/wala/util/graph/OrderedMultiGraph.java b/util/src/main/java/com/ibm/wala/util/graph/OrderedMultiGraph.java
index aeccc1c74b..8410744c76 100644
--- a/util/src/main/java/com/ibm/wala/util/graph/OrderedMultiGraph.java
+++ b/util/src/main/java/com/ibm/wala/util/graph/OrderedMultiGraph.java
@@ -10,10 +10,12 @@
  */
 package com.ibm.wala.util.graph;
 
+import org.jspecify.annotations.Nullable;
+
 public interface OrderedMultiGraph<T> extends Graph<T> {
 
   /** get the ith successor of a node */
-  T getSuccessor(T node, int i);
+  @Nullable T getSuccessor(T node, int i);
 
   /** add an edge and record it so dst is the ith successor of src */
   void addEdge(int i, T src, T dst);
diff --git a/util/src/main/java/com/ibm/wala/util/graph/impl/BasicOrderedMultiGraph.java b/util/src/main/java/com/ibm/wala/util/graph/impl/BasicOrderedMultiGraph.java
index 8cd367ad3f..12d8e8a464 100644
--- a/util/src/main/java/com/ibm/wala/util/graph/impl/BasicOrderedMultiGraph.java
+++ b/util/src/main/java/com/ibm/wala/util/graph/impl/BasicOrderedMultiGraph.java
@@ -141,7 +141,7 @@ public void removeOutgoingEdges(T node) throws UnimplementedError {
   }
 
   @Override
-  public T getSuccessor(T node, int i) throws IllegalArgumentException {
+  public @Nullable T getSuccessor(T node, int i) throws IllegalArgumentException {
     SimpleVector<T> s = successorEdges.get(node);
     if (s == null) {
       throw new IllegalArgumentException("no successors for node " + node);
diff --git a/util/src/main/java/com/ibm/wala/util/tables/Query.java b/util/src/main/java/com/ibm/wala/util/tables/Query.java
index f47b26da4c..1bb9127ddb 100644
--- a/util/src/main/java/com/ibm/wala/util/tables/Query.java
+++ b/util/src/main/java/com/ibm/wala/util/tables/Query.java
@@ -18,6 +18,7 @@
 import java.util.Map;
 import java.util.function.Predicate;
 import org.jspecify.annotations.NullUnmarked;
+import org.jspecify.annotations.Nullable;
 
 /** Misc SQL-like support for queries on tables */
 public class Query {
@@ -28,12 +29,12 @@ public class Query {
    * @throws IllegalArgumentException if t == null
    */
   @NullUnmarked
-  public static <T> Collection<Map<String, T>> selectStarWhereEquals(
+  public static <T> Collection<Map<String, @Nullable T>> selectStarWhereEquals(
       Table<T> t, String column, T value) throws IllegalArgumentException {
     checkArgument(t != null, "t == null");
-    Collection<Map<String, T>> result = new ArrayList<>();
+    Collection<Map<String, @Nullable T>> result = new ArrayList<>();
     for (int i = 0; i < t.getNumberOfRows(); i++) {
-      Map<String, T> p = t.row2Map(i);
+      Map<String, @Nullable T> p = t.row2Map(i);
       if (p.get(column).equals(value)) {
         result.add(p);
       }
@@ -43,11 +44,11 @@ public static <T> Collection<Map<String, T>> selectStarWhereEquals(
 
   /** SELECT attribute FROM t where column=value */
   @SuppressWarnings("NullAway") // to enable JSpecifyExperimental
-  public static <T> Collection<T> selectWhereEquals(
+  public static <T> Collection<@Nullable T> selectWhereEquals(
       Table<T> t, String attribute, String column, T value) {
-    Collection<Map<String, T>> rows = selectStarWhereEquals(t, column, value);
-    Collection<T> result = HashSetFactory.make();
-    for (Map<String, T> p : rows) {
+    Collection<Map<String, @Nullable T>> rows = selectStarWhereEquals(t, column, value);
+    Collection<@Nullable T> result = HashSetFactory.make();
+    for (Map<String, @Nullable T> p : rows) {
       result.add(p.get(attribute));
     }
     return result;
@@ -55,12 +56,12 @@ public static <T> Collection<T> selectWhereEquals(
 
   /** SELECT attribute FROM t where P(column) */
   @SuppressWarnings("NullAway") // to enable JSpecifyExperimental
-  public static <T> Collection<Map<String, T>> selectStarWhere(
-      Table<T> t, String column, Predicate<T> P) {
+  public static <T> Collection<Map<String, @Nullable T>> selectStarWhere(
+      Table<T> t, String column, Predicate<@Nullable T> P) {
     checkArgument(t != null, "t == null");
-    Collection<Map<String, T>> c = new ArrayList<>();
+    Collection<Map<String, @Nullable T>> c = new ArrayList<>();
     for (int i = 0; i < t.getNumberOfRows(); i++) {
-      Map<String, T> p = t.row2Map(i);
+      Map<String, @Nullable T> p = t.row2Map(i);
       T s = p.get(column);
       if (P.test(s)) {
         c.add(p);
@@ -70,18 +71,18 @@ public static <T> Collection<Map<String, T>> selectStarWhere(
   }
 
   public static <T> Table<T> viewWhereEquals(Table<T> t, String column, T value) {
-    Collection<Map<String, T>> c = selectStarWhereEquals(t, column, value);
+    Collection<Map<String, @Nullable T>> c = selectStarWhereEquals(t, column, value);
     Table<T> result = new Table<>(t);
-    for (Map<String, T> p : c) {
+    for (Map<String, @Nullable T> p : c) {
       result.addRow(p);
     }
     return result;
   }
 
   public static StringTable viewWhereEquals(StringTable t, String column, String value) {
-    Collection<Map<String, String>> c = selectStarWhereEquals(t, column, value);
+    Collection<Map<String, @Nullable String>> c = selectStarWhereEquals(t, column, value);
     StringTable result = new StringTable(t);
-    for (Map<String, String> p : c) {
+    for (Map<String, @Nullable String> p : c) {
       result.addRow(p);
     }
     return result;
diff --git a/util/src/main/java/com/ibm/wala/util/tables/Table.java b/util/src/main/java/com/ibm/wala/util/tables/Table.java
index 000de367e9..1f0d973b45 100644
--- a/util/src/main/java/com/ibm/wala/util/tables/Table.java
+++ b/util/src/main/java/com/ibm/wala/util/tables/Table.java
@@ -11,12 +11,14 @@
 package com.ibm.wala.util.tables;
 
 import static com.google.common.base.Preconditions.checkArgument;
+import static java.util.Objects.requireNonNull;
 
 import com.ibm.wala.util.collections.HashMapFactory;
 import com.ibm.wala.util.collections.SimpleVector;
 import com.ibm.wala.util.intset.BitVector;
 import java.util.ArrayList;
 import java.util.Map;
+import org.jspecify.annotations.Nullable;
 
 public class Table<T> {
 
@@ -61,7 +63,7 @@ public String toString() {
     int[] format = computeColumnWidths();
     StringBuilder result = new StringBuilder();
     for (int i = 0; i < getNumberOfColumns(); i++) {
-      StringBuilder heading = new StringBuilder(getColumnHeading(i));
+      StringBuilder heading = new StringBuilder(requireNonNull(getColumnHeading(i)));
       padWithSpaces(heading, format[i]);
       result.append(heading);
     }
@@ -78,7 +80,7 @@ public String toString() {
     return result.toString();
   }
 
-  public synchronized T getElement(int row, int column) {
+  public synchronized @Nullable T getElement(int row, int column) {
     try {
       SimpleVector<T> r = rows.get(row);
       return r.get(column);
@@ -88,14 +90,15 @@ public synchronized T getElement(int row, int column) {
   }
 
   /** Note that column indices start at zero */
-  public synchronized String getColumnHeading(int i) {
+  public synchronized @Nullable String getColumnHeading(int i) {
     return columnHeadings.get(i);
   }
 
   public int[] computeColumnWidths() {
     int[] result = new int[getNumberOfColumns()];
     for (int i = 0; i < getNumberOfColumns(); i++) {
-      result[i] = columnHeadings.get(i).length() + 1;
+      // Every column counted by getNumberOfColumns() has a heading.
+      result[i] = requireNonNull(columnHeadings.get(i)).length() + 1;
     }
     for (int j = 0; j < getNumberOfRows(); j++) {
       for (int i = 0; i < getNumberOfColumns(); i++) {
@@ -115,15 +118,15 @@ public synchronized int getNumberOfRows() {
     return rows.size();
   }
 
-  public synchronized Map<String, T> row2Map(int row) {
-    Map<String, T> result = HashMapFactory.make();
+  public synchronized Map<String, @Nullable T> row2Map(int row) {
+    Map<String, @Nullable T> result = HashMapFactory.make();
     for (int j = 0; j < getNumberOfColumns(); j++) {
-      result.put(getColumnHeading(j), getElement(row, j));
+      result.put(requireNonNull(getColumnHeading(j)), getElement(row, j));
     }
     return result;
   }
 
-  public synchronized void addRow(Map<String, T> p) {
+  public synchronized void addRow(Map<String, ? extends @Nullable T> p) {
     if (p == null) {
       throw new IllegalArgumentException("null p " + p);
     }
@@ -134,11 +137,11 @@ public synchronized void addRow(Map<String, T> p) {
     }
   }
 
-  public synchronized void removeRow(Map<String, T> p) {
+  public synchronized void removeRow(Map<String, ? extends @Nullable T> p) {
     checkArgument(p != null, "p is null");
     BitVector toRemove = new BitVector();
     for (int i = 0; i < rows.size(); i++) {
-      Map<String, T> row = row2Map(i);
+      Map<String, @Nullable T> row = row2Map(i);
       if (row.equals(p)) {
         toRemove.set(i);
       }
````

## The author's notes

- `SimpleVector.get(int)` at the base commit: annotated `@NullUnmarked`, declared return type `T`, null for any position
  never set and for any index past the stored values. Effect of `@NullUnmarked`: no nullness for the return value, so
  NullAway checks no caller's dereference of it.
- Change: `@NullUnmarked` removed from `SimpleVector.get`; return type and cast declared `@Nullable T`. The nullable
  result carried into the APIs that return what `get` returns: `BasicTree.getChild`, `OrderedMultiGraph.getSuccessor` and
  its `BasicOrderedMultiGraph` implementation, `Table.getElement`, `Table.getColumnHeading`, the row maps of
  `Table.row2Map`, the results of `Query.selectStarWhereEquals`, `selectStarWhere`, and `selectWhereEquals`.
- `Query.selectStarWhere` predicates now typed `Predicate<@Nullable T>`; `Table.addRow` and `removeRow` take maps with
  nullable values.
- `Table`: `requireNonNull` on column headings where an operation needs one, since every column that
  `getNumberOfColumns()` counts has a heading.
- Runtime behavior of every method unchanged. Breaking only for callers that run a nullness checker: they handle the
  nullable results and use nullable value or element types.
- `RELEASE-NOTES.md` entry added, with the list of affected APIs.
- New tests: the existing results for a missing slot, child, successor, and table cell (null), each through the API
  that returns it. Uses in `core` inspected: they compile with javac and ECJ; `core` runs no NullAway.
