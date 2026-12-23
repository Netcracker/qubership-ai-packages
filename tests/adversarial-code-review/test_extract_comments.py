"""extract-comments.py on a change committed to a scratch repository: which doc comments it selects through sb, and
what it prints where sb cannot outline a file or is not there."""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "..", "agent-packages", "adversarial-code-review", ".apm",
                      "skills", "adversarial-code-review", "scripts", "extract-comments.py")

EXAMPLE_JAVA = "/** Says hello. */\nclass Example {}\n"
EXAMPLE_REPORT = "### lines 1-1: Example\n```java\n    1  /** Says hello. */\n    2  class Example {}\n```\n\n"


class ExtractCommentsTest(unittest.TestCase):
    def setUp(self):
        self.repo = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.repo)
        self.git("init", "-q")
        self.git("commit", "-q", "--allow-empty", "-m", "base")
        self.base = self.git("rev-parse", "HEAD").strip()

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@example.test", *args],
                              capture_output=True, text=True, check=True).stdout

    def commit(self, files):
        """Commit files, a mapping of path to str or bytes content, on top of the base commit."""
        for path, content in files.items():
            full = os.path.join(self.repo, path)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "wb") as fh:
                fh.write(content.encode("utf-8") if isinstance(content, str) else content)
        self.git("add", "--all")
        self.git("commit", "-q", "-m", "head")

    def rebase_on_head(self, files):
        """Commit files as the new base, so the next commit is a change to them."""
        self.commit(files)
        self.base = self.git("rev-parse", "HEAD").strip()

    def run_script(self, *extra, env=None):
        """Run the script with the extra arguments; its output is decoded without newline translation, so a `\\r` in a path survives."""
        result = subprocess.run([sys.executable, SCRIPT, "--diff-base", self.base, "--repo", self.repo, *extra],
                                capture_output=True, env=env)
        return subprocess.CompletedProcess(result.args, result.returncode, result.stdout.decode("utf-8"),
                                           result.stderr.decode("utf-8"))

    def path_with(self, sb_script=None):
        """Return an environment whose PATH holds git and, where sb_script is given, an `sb` that runs it."""
        bin_dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, bin_dir)
        os.symlink(shutil.which("git"), os.path.join(bin_dir, "git"))
        if sb_script is not None:
            sb = os.path.join(bin_dir, "sb")
            with open(sb, "w") as fh:
                fh.write("#!/bin/sh\n" + sb_script)
            os.chmod(sb, 0o755)
        return dict(os.environ, PATH=bin_dir)


@unittest.skipUnless(shutil.which("sb"), "sb (ast-bro) is not installed")
class SelectionTest(ExtractCommentsTest):
    def test_a_changed_path_with_a_space_is_read_whole(self):
        self.commit({"space dir/Example.java": EXAMPLE_JAVA})
        result = self.run_script()
        self.assertEqual((0, "## space dir/Example.java\n\n" + EXAMPLE_REPORT, ""),
                         (result.returncode, result.stdout, result.stderr))

    def test_a_changed_path_with_a_carriage_return_is_read_whole(self):
        self.commit({"cr\rdir/Example.java": EXAMPLE_JAVA})
        result = self.run_script()
        self.assertEqual((0, "## cr\rdir/Example.java\n\n" + EXAMPLE_REPORT, ""),
                         (result.returncode, result.stdout, result.stderr))

    def test_a_changed_path_with_a_non_ascii_name_and_a_space_is_read_whole(self):
        self.commit({"café dir/Example.java": EXAMPLE_JAVA})
        result = self.run_script()
        self.assertEqual((0, "## café dir/Example.java\n\n" + EXAMPLE_REPORT, ""),
                         (result.returncode, result.stdout, result.stderr))

    def test_a_file_with_a_byte_order_mark_keeps_its_first_comment(self):
        self.commit({"b/Example.java": b"\xef\xbb\xbf" + EXAMPLE_JAVA.encode("utf-8")})
        result = self.run_script()
        self.assertEqual((0, "## b/Example.java\n\n" + EXAMPLE_REPORT, ""),
                         (result.returncode, result.stdout, result.stderr))

    def test_a_doc_comment_is_selected_only_when_the_change_touches_it(self):
        self.rebase_on_head({"b/Retry.java": "class Retry {\n"
                                             "  /** Whether to retry. */\n"
                                             "  boolean retry(int n) {\n"
                                             "    return n < 3;\n"
                                             "  }\n"
                                             "\n"
                                             "  /** Delay in ms. */\n"
                                             "  long delay(int n) {\n"
                                             "    return 100L * n;\n"
                                             "  }\n"
                                             "}\n"})
        self.commit({"b/Retry.java": "class Retry {\n"
                                     "  /** Whether to retry. */\n"
                                     "  boolean retry(int n) {\n"
                                     "    return n < 3 && n >= 0;\n"
                                     "  }\n"
                                     "\n"
                                     "  /** Delay in ms, doubling. */\n"
                                     "  long delay(int n) {\n"
                                     "    return 100L << n;\n"
                                     "  }\n"
                                     "}\n"})
        result = self.run_script()
        report = ("## b/Retry.java\n\n### lines 7-7: Retry.delay\n```java\n    7    /** Delay in ms, doubling. */\n"
                  "    8    long delay(int n) {\n```\n\n")
        self.assertEqual((0, report, ""), (result.returncode, result.stdout, result.stderr))

    def test_a_comment_that_only_lost_a_line_is_read(self):
        self.rebase_on_head({"b/Example.java": "class Example {\n  /**\n   * Locks.\n"
                                               "   * The caller must hold the lock.\n   */\n  void run() {}\n}\n"})
        self.commit({"b/Example.java": "class Example {\n  /**\n   * Locks.\n   */\n  void run() {}\n}\n"})
        result = self.run_script()
        report = ("## b/Example.java\n\n### lines 2-4: Example.run\n```java\n    2    /**\n    3     * Locks.\n"
                  "    4     */\n    5    void run() {}\n```\n\n")
        self.assertEqual((0, report, ""), (result.returncode, result.stdout, result.stderr))

    def test_a_deletion_between_code_lines_selects_no_comment(self):
        self.rebase_on_head({"b/Example.java": "/** Says hello. */\nclass Example {\n  int a;\n  int b;\n}\n"})
        self.commit({"b/Example.java": "/** Says hello. */\nclass Example {\n  int a;\n}\n"})
        result = self.run_script()
        self.assertEqual((0, "", ""), (result.returncode, result.stdout, result.stderr))

    def test_a_renamed_file_shows_only_the_comments_the_change_edits(self):
        self.rebase_on_head({"b/Retry.java": "class Retry {\n"
                                             "  /** Whether to retry. */\n"
                                             "  boolean retry(int n) {\n"
                                             "    return n < 3;\n"
                                             "  }\n"
                                             "\n"
                                             "  /** Delay in ms. */\n"
                                             "  long delay(int n) {\n"
                                             "    return 100L * n;\n"
                                             "  }\n"
                                             "}\n"})
        self.git("mv", "b/Retry.java", "b/Backoff.java")
        self.commit({"b/Backoff.java": "class Retry {\n"
                                       "  /** Whether to retry. */\n"
                                       "  boolean retry(int n) {\n"
                                       "    return n < 3;\n"
                                       "  }\n"
                                       "\n"
                                       "  /** Delay in ms, doubling. */\n"
                                       "  long delay(int n) {\n"
                                       "    return 100L * n;\n"
                                       "  }\n"
                                       "}\n"})
        result = self.run_script()
        report = ("## b/Backoff.java\n\n### lines 7-7: Retry.delay\n```java\n    7    /** Delay in ms, doubling. */\n"
                  "    8    long delay(int n) {\n```\n\n")
        self.assertEqual((0, report, ""), (result.returncode, result.stdout, result.stderr))

    def test_a_deletion_above_a_comment_selects_it_only_when_the_comment_lost_a_line(self):
        self.rebase_on_head({"lib.rs": "fn a() {}\n"
                                       "\n"
                                       "/// Runs.\n"
                                       "fn run() {}\n"
                                       "\n"
                                       "/// Old first.\n"
                                       "/// Second.\n"
                                       "fn g() {}\n"})
        self.commit({"lib.rs": "/// Runs.\n"
                               "fn run() {}\n"
                               "\n"
                               "/// Second.\n"
                               "fn g() {}\n"})
        result = self.run_script()
        report = "## lib.rs\n\n### lines 4-4: g\n```rust\n    4  /// Second.\n    5  fn g() {}\n```\n\n"
        self.assertEqual((0, report, ""), (result.returncode, result.stdout, result.stderr))

    def test_a_rewrite_below_a_comment_selects_it_only_when_the_comment_lost_a_line(self):
        self.rebase_on_head({"lib.rs": "/// Doc.\n"
                                       "/// Extra.\n"
                                       "fn f() {}\n"
                                       "\n"
                                       "/// Kept.\n"
                                       "fn g() {}\n"})
        self.commit({"lib.rs": "/// Doc.\n"
                               "fn f(x: i32) {}\n"
                               "\n"
                               "/// Kept.\n"
                               "fn g(y: i32) {}\n"})
        result = self.run_script()
        report = "## lib.rs\n\n### lines 1-1: f\n```rust\n    1  /// Doc.\n    2  fn f(x: i32) {}\n```\n\n"
        self.assertEqual((0, report, ""), (result.returncode, result.stdout, result.stderr))

    def test_a_comment_that_lost_its_first_line_in_a_hunk_with_the_field_above_is_read(self):
        self.rebase_on_head({"lib.rs": "pub struct Server {\n    pub host: String,\n    /// Port to dial.\n"
                                       "    /// Zero picks a free one.\n    pub port: u16,\n}\n"})
        self.commit({"lib.rs": "pub struct Server {\n    pub addr: String,\n"
                               "    /// Zero picks a free one.\n    pub port: u16,\n}\n"})
        result = self.run_script()
        report = ("## lib.rs\n\n### lines 3-3: Server.port\n```rust\n    3      /// Zero picks a free one.\n"
                  "    4      pub port: u16,\n```\n\n")
        self.assertEqual((0, report, ""), (result.returncode, result.stdout, result.stderr))

    def test_an_attribute_changed_under_a_comment_does_not_select_it(self):
        self.rebase_on_head({"lib.rs": "/// A point.\n#[derive(Debug)]\npub struct Point;\n\n"
                                       "/// A line.\n#[derive(Debug)]\npub struct Line;\n"})
        self.commit({"lib.rs": "/// A point.\n#[derive(Debug, Clone)]\npub struct Point;\n\n"
                               "/// A straight line.\n#[derive(Debug, Clone)]\npub struct Line;\n"})
        result = self.run_script()
        report = ("## lib.rs\n\n### lines 5-5: Line\n```rust\n    5  /// A straight line.\n"
                  "    6  #[derive(Debug, Clone)]\n    7  pub struct Line;\n```\n\n")
        self.assertEqual((0, report, ""), (result.returncode, result.stdout, result.stderr))

    def test_a_plain_comment_or_an_attribute_deleted_next_to_a_comment_does_not_select_it(self):
        self.rebase_on_head({"lib.rs": "// note\n/// Runs.\nfn run() {}\n\n"
                                       "/// Stops.\n// note\nfn stop() {}\n\n"
                                       "/// Waits.\n/* legacy */\nfn wait() {}\n\n"
                                       "/// Polls.\n#[inline]\nfn poll() {}\n\n"
                                       "/// Old.\n// note\nfn edited() {}\n"})
        self.commit({"lib.rs": "/// Runs.\nfn run() {}\n\n"
                               "/// Stops.\nfn stop() {}\n\n"
                               "/// Waits.\nfn wait() {}\n\n"
                               "/// Polls.\nfn poll() {}\n\n"
                               "/// New.\nfn edited() {}\n"})
        result = self.run_script()
        report = "## lib.rs\n\n### lines 13-13: edited\n```rust\n   13  /// New.\n   14  fn edited() {}\n```\n\n"
        self.assertEqual((0, report, ""), (result.returncode, result.stdout, result.stderr))

    def test_code_edited_on_the_line_of_a_comment_does_not_select_it(self):
        self.rebase_on_head({"b/Example.java": "class Example {\n  /** Bar. */ int bar() { return 1; }\n"
                                               "  /** Baz. */ int baz() { return 1; }\n}\n"})
        self.commit({"b/Example.java": "class Example {\n  /** Bar. */ int bar() { return 2; }\n"
                                       "  /** Baz, doubled. */ int baz() { return 2; }\n}\n"})
        result = self.run_script()
        report = ("## b/Example.java\n\n### lines 3-3: Example.baz\n```java\n"
                  "    3    /** Baz, doubled. */ int baz() { return 2; }\n```\n\n")
        self.assertEqual((0, report, ""), (result.returncode, result.stdout, result.stderr))

    def test_a_python_docstring_edited_in_an_unchanged_function_is_read(self):
        self.rebase_on_head({"m.py": "def f(x):\n    \"\"\"Doubles x.\"\"\"\n    return 2 * x\n"})
        self.commit({"m.py": "def f(x):\n    \"\"\"Returns twice x.\"\"\"\n    return 2 * x\n"})
        result = self.run_script()
        report = ("## m.py\n\n### lines 2-2: f\n```python\n    1  def f(x):\n"
                  "    2      \"\"\"Returns twice x.\"\"\"\n```\n\n")
        self.assertEqual((0, report, ""), (result.returncode, result.stdout, result.stderr))

    def test_a_javadoc_edited_on_an_unchanged_method_is_read(self):
        self.rebase_on_head({"b/Example.java": "class Example {\n  /**\n   * Locks.\n   */\n  void run() {}\n}\n"})
        self.commit({"b/Example.java": "class Example {\n  /**\n   * Locks once.\n   */\n  void run() {}\n}\n"})
        result = self.run_script()
        report = ("## b/Example.java\n\n### lines 2-4: Example.run\n```java\n    2    /**\n    3     * Locks once.\n"
                  "    4     */\n    5    void run() {}\n```\n\n")
        self.assertEqual((0, report, ""), (result.returncode, result.stdout, result.stderr))

    def test_a_renamed_file_with_an_unchanged_comment_selects_nothing(self):
        content = ("class Retry {\n  /** Delay in ms. */ long delay() { return 100L; }\n\n"
                   "  /** Whether to retry. */\n  boolean retry(int n) {\n    return n < 3;\n  }\n}\n")
        self.rebase_on_head({"b/Retry.java": content})
        self.git("mv", "b/Retry.java", "b/Backoff.java")
        self.commit({"b/Backoff.java": content.replace("100L", "200L")})
        # Git has to pair the two files, or this is a deleted file and an added one.
        self.assertRegex(self.git("diff", "--name-status", "-M", self.base, "HEAD"), r"\AR\d+\t")
        result = self.run_script()
        self.assertEqual((0, "", ""), (result.returncode, result.stdout, result.stderr))

    def test_an_overload_added_above_others_is_the_only_one_selected(self):
        self.rebase_on_head({"b/Example.java": "class Example {\n  /** Adds ints. */\n  void add(int a) {}\n"
                                               "  /** Adds longs. */\n  void add(long a) {}\n}\n"})
        self.commit({"b/Example.java": "class Example {\n  /** Adds bytes. */\n  void add(byte a) {}\n"
                                       "  /** Adds ints. */\n  void add(int a, int b) {}\n"
                                       "  /** Adds longs. */\n  void add(long a) {}\n}\n"})
        result = self.run_script()
        report = ("## b/Example.java\n\n### lines 2-2: Example.add\n```java\n    2    /** Adds bytes. */\n"
                  "    3    void add(byte a) {}\n```\n\n")
        self.assertEqual((0, report, ""), (result.returncode, result.stdout, result.stderr))

    def test_a_comment_moved_between_overloads_is_read_on_the_one_that_gained_it(self):
        self.rebase_on_head({"b/Example.java": "class Example {\n  /** Adds. */\n  void add(int a) {}\n"
                                               "  void add(long a) {}\n}\n"})
        self.commit({"b/Example.java": "class Example {\n  void add(int a) {}\n"
                                       "  /** Adds. */\n  void add(long a) {}\n}\n"})
        result = self.run_script()
        report = ("## b/Example.java\n\n### lines 3-3: Example.add\n```java\n    3    /** Adds. */\n"
                  "    4    void add(long a) {}\n```\n\n")
        self.assertEqual((0, report, ""), (result.returncode, result.stdout, result.stderr))

    def test_a_comment_split_by_an_attribute_is_numbered_from_its_first_line_to_its_last(self):
        self.commit({"lib.rs": "/// First.\n#[inline]\n/// Last.\n#[must_use]\nfn f() {}\n"})
        result = self.run_script()
        report = ("## lib.rs\n\n### lines 1-3: f\n```rust\n    1  /// First.\n    2  #[inline]\n    3  /// Last.\n"
                  "    4  #[must_use]\n    5  fn f() {}\n```\n\n")
        self.assertEqual((0, report, ""), (result.returncode, result.stdout, result.stderr))

    def test_a_wrapped_parameter_list_is_shown_whole(self):
        self.commit({"b/Example.java": "class Example {\n"
                                       "  /** Adds. */\n"
                                       "  public static int add(\n"
                                       "      int a,\n"
                                       "      int b) {\n"
                                       "    return a + b;\n"
                                       "  }\n"
                                       "}\n"})
        result = self.run_script()
        report = ("## b/Example.java\n\n### lines 2-2: Example.add\n```java\n    2    /** Adds. */\n"
                  "    3    public static int add(\n    4        int a,\n    5        int b) {\n```\n\n")
        self.assertEqual((0, report, ""), (result.returncode, result.stdout, result.stderr))

    def test_a_comment_on_the_line_of_its_declaration_is_read(self):
        self.commit({"b/Example.java": "class Example {\n  /** Bar. */ int bar() { return 1; }\n}\n"})
        result = self.run_script()
        report = ("## b/Example.java\n\n### lines 2-2: Example.bar\n```java\n"
                  "    2    /** Bar. */ int bar() { return 1; }\n```\n\n")
        self.assertEqual((0, report, ""), (result.returncode, result.stdout, result.stderr))

    def test_an_annotated_declaration_is_shown_through_the_line_that_names_it(self):
        self.commit({"b/Example.java": "class Example {\n  /** Runs. */\n  @Override\n  public void run() {}\n}\n"})
        result = self.run_script()
        report = ("## b/Example.java\n\n### lines 2-2: Example.run\n```java\n    2    /** Runs. */\n"
                  "    3    @Override\n    4    public void run() {}\n```\n\n")
        self.assertEqual((0, report, ""), (result.returncode, result.stdout, result.stderr))

    def test_a_python_docstring_follows_its_def_past_a_decorator_that_names_it(self):
        self.commit({"m.py": "@register(\"f\")\ndef f(x):\n    \"\"\"Doubles x.\n\n    Pure.\n    \"\"\"\n"
                             "    return 2 * x\n"})
        result = self.run_script()
        report = ("## m.py\n\n### lines 3-6: f\n```python\n    1  @register(\"f\")\n    2  def f(x):\n"
                  "    3      \"\"\"Doubles x.\n    4  \n    5      Pure.\n    6      \"\"\"\n```\n\n")
        self.assertEqual((0, report, ""), (result.returncode, result.stdout, result.stderr))

    def test_a_python_docstring_is_selected_only_when_the_change_touches_it(self):
        self.rebase_on_head({"a.py": "def f(x):\n    \"\"\"Doubles x.\"\"\"\n    return 2 * x\n",
                             "b.py": "def g(x):\n    \"\"\"Halves x.\n\n    Rounds down.\n    \"\"\"\n"
                                     "    return x // 2\n"})
        self.commit({"a.py": "def f(x):\n    \"\"\"Doubles x.\"\"\"\n    return x + x\n",
                     "b.py": "def g(x):\n    \"\"\"Halves x.\n    \"\"\"\n    return x // 2\n"})
        result = self.run_script()
        report = ("## b.py\n\n### lines 2-3: g\n```python\n    1  def g(x):\n    2      \"\"\"Halves x.\n"
                  "    3      \"\"\"\n```\n\n")
        self.assertEqual((0, report, ""), (result.returncode, result.stdout, result.stderr))

    def test_a_submodule_comes_as_its_diff_and_the_files_beside_it_are_read(self):
        self.commit({"b/Example.java": EXAMPLE_JAVA})
        # A submodule's commit lives in its own repository, not in this one.
        self.git("update-index", "--add", "--cacheinfo", "160000,0123456789abcdef0123456789abcdef01234567,sub")
        self.git("commit", "-q", "-m", "submodule")
        result = self.run_script()
        rest = ("## sub: sb found no declaration in it, so here is its diff\n\n```diff\n"
                f"{self.git('diff', self.base + '...HEAD', '--', 'sub')}```\n\n")
        self.assertEqual((0, "## b/Example.java\n\n" + EXAMPLE_REPORT + rest, ""),
                         (result.returncode, result.stdout, result.stderr))

    def test_a_file_re_encoded_from_latin_1_is_read(self):
        self.rebase_on_head({"b/Example.java": "/** caf\xe9 */\nclass Example {}\n".encode("latin-1")})
        self.commit({"b/Example.java": "/** caf\xe9 */\nclass Example {}\n"})
        result = self.run_script()
        report = ("## b/Example.java\n\n### lines 1-1: Example\n```java\n    1  /** caf\xe9 */\n"
                  "    2  class Example {}\n```\n\n")
        self.assertEqual((0, report, ""), (result.returncode, result.stdout, result.stderr))

    def test_a_file_sb_does_not_outline_comes_as_its_diff_after_the_others(self):
        self.commit({"a.png": b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR", "b/Example.java": EXAMPLE_JAVA,
                     "c.yaml": "# Port.\nport: 1\n"})
        result = self.run_script()
        rest = "".join(f"## {p}: sb found no declaration in it, so here is its diff\n\n```diff\n"
                       f"{self.git('diff', self.base + '...HEAD', '--', p)}```\n\n" for p in ("a.png", "c.yaml"))
        self.assertEqual((0, "## b/Example.java\n\n" + EXAMPLE_REPORT + rest, ""),
                         (result.returncode, result.stdout, result.stderr))

    def test_a_renamed_file_sb_does_not_outline_comes_as_the_diff_of_the_rename(self):
        lines = [f"key{i}: {i}\n" for i in range(20)]
        self.rebase_on_head({"old.yaml": "".join(lines)})
        self.git("mv", "old.yaml", "new.yaml")
        self.commit({"new.yaml": "".join(lines).replace("key7: 7\n", "key7: 70\n")})
        result = self.run_script()
        self.assertEqual((0, ""), (result.returncode, result.stderr))
        self.assertIn("rename from old.yaml\nrename to new.yaml\n", result.stdout)
        self.assertEqual(["-key7: 7", "+key7: 70"],
                         [line for line in result.stdout.splitlines() if re.match(r"[-+](?![-+])", line)])

    def test_a_diff_is_printed_up_to_1000_lines_and_replaced_by_its_command_above_that(self):
        # The diff of an added file has six lines above its content.
        self.commit({"a.yaml": "k: 1\n" * 994, "b lock.yaml": "k: 1\n" * 995})
        result = self.run_script()
        shown = ("## a.yaml: sb found no declaration in it, so here is its diff\n\n```diff\n"
                 f"{self.git('diff', self.base + '...HEAD', '--', 'a.yaml')}```\n\n")
        replaced = ("## b lock.yaml: sb found no declaration in it, and its diff has 1001 lines; to read it, run\n\n"
                    f"```bash\ngit -C {self.repo} --literal-pathspecs diff -M {self.base}...HEAD -- 'b lock.yaml'\n"
                    "```\n\n")
        self.assertEqual((0, shown + replaced, ""), (result.returncode, result.stdout, result.stderr))

    def test_an_excluded_path_is_left_out(self):
        self.commit({"b/Example.java": EXAMPLE_JAVA, "gen/Example.java": EXAMPLE_JAVA, "gen/c.yaml": "port: 1\n"})
        result = self.run_script("--exclude", "gen/")
        self.assertEqual((0, "## b/Example.java\n\n" + EXAMPLE_REPORT, ""),
                         (result.returncode, result.stdout, result.stderr))


CRASHING_SB = """echo 'Traceback (most recent call last):
  File "sb", line 5, in fetch
KeyError: linux-x86_64

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "sb", line 10, in <module>
RuntimeError: download failed: 404
For more information check: https://example.com/404' >&2
exit 1
"""


class FallbackTest(ExtractCommentsTest):
    def test_without_sb_an_excluded_path_is_left_out_of_the_diff(self):
        self.commit({"b/Example.java": EXAMPLE_JAVA, "gen/c.yaml": "port: 1\n"})
        result = self.run_script("--exclude", "gen/", env=self.path_with())
        self.assertEqual((0, self.git("diff", self.base + "...HEAD", "--", "b")), (result.returncode, result.stdout))

    def test_without_sb_the_whole_diff_is_printed(self):
        self.commit({"b/Example.java": EXAMPLE_JAVA})
        result = self.run_script(env=self.path_with())
        self.assertEqual((0, self.git("diff", self.base + "...HEAD"),
                          "extract-comments: sb is not on PATH; printing the diff instead."
                          " sb is the CLI of ast-bro: https://github.com/aeroxy/ast-bro\n"),
                         (result.returncode, result.stdout, result.stderr))

    def test_when_sb_fails_the_whole_diff_is_printed_with_its_reason(self):
        self.commit({"b/Example.java": EXAMPLE_JAVA})
        result = self.run_script(env=self.path_with("echo 'error: index is locked' >&2\nexit 3\n"))
        self.assertEqual((0, self.git("diff", self.base + "...HEAD"),
                          "extract-comments: sb map exited with 3: error: index is locked;"
                          " printing the diff instead\n"),
                         (result.returncode, result.stdout, result.stderr))

    def test_when_sb_fails_with_a_traceback_the_last_exception_is_the_reason(self):
        self.commit({"b/Example.java": EXAMPLE_JAVA})
        result = self.run_script(env=self.path_with(CRASHING_SB))
        self.assertEqual((0, self.git("diff", self.base + "...HEAD"),
                          "extract-comments: sb map exited with 1: RuntimeError: download failed: 404;"
                          " printing the diff instead\n"),
                         (result.returncode, result.stdout, result.stderr))


if __name__ == "__main__":
    unittest.main()
