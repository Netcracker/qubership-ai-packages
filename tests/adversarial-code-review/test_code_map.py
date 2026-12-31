"""code-map.py on a change committed to a scratch repository. Without an sb on PATH the map has no declarations, and its
output depends only on git; a fake sb, a Python script, answers `map` and `callers` with fixed JSON."""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "..", "agent-packages", "adversarial-code-review", ".apm",
                      "skills", "adversarial-code-review", "scripts", "code-map.py")

HEADER = ("# Code map\n\nAdded lines per directory.\n\n"
          "| Directory | Code | Tests | Instructions | Decision records | Deployment | API contracts | Docs | Data |"
          " Config | Generated or lock |\n"
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n")


def label_sb(path, callers):
    """Return the source of a fake sb: path declares the function `label`, and each file of callers calls it."""
    return f"""import json, sys
if sys.argv[1] == "map":
    decl = {{"kind": "function", "name": "label", "start_line": 1, "end_line": 1}}
    print(json.dumps({{"files": [{{"path": p, "declarations": [decl] if p == {path!r} else []}}
                                for p in sys.argv[4:]]}}))
else:
    print(json.dumps({{"matches": [{{"file": f, "target": {path!r} + "::label"}} for f in {callers!r}]}}))
"""


class CodeMapTest(unittest.TestCase):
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
        """Commit files, a mapping of path to content, or to None for a deletion."""
        for path, content in files.items():
            full = os.path.join(self.repo, path)
            if content is None:
                os.remove(full)
                continue
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w") as fh:
                fh.write(content)
        self.git("add", "--all")
        self.git("commit", "-q", "-m", "change")

    def rebase_on_head(self, files):
        """Commit files as the new base, so the next commit is a change to them."""
        self.commit(files)
        self.base = self.git("rev-parse", "HEAD").strip()

    def run_script(self, *extra, sb=None, stderr=False):
        """Run the script with only git on PATH, and an `sb` that runs the Python source sb where it is given.

        Return the output, or the output and the error stream where stderr is true."""
        bin_dir = self.sb_dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, bin_dir)
        os.symlink(shutil.which("git"), os.path.join(bin_dir, "git"))
        if sb is not None:
            with open(os.path.join(bin_dir, "sb"), "w") as fh:
                fh.write(f"#!{sys.executable}\n{sb}")
            os.chmod(os.path.join(bin_dir, "sb"), 0o755)
        result = subprocess.run([sys.executable, SCRIPT, "--diff-base", self.base, "--repo", self.repo, *extra],
                                capture_output=True, text=True, env=dict(os.environ, PATH=bin_dir))
        self.assertEqual(0, result.returncode, result.stderr)
        return (result.stdout, result.stderr) if stderr else result.stdout

    def test_a_file_counts_as_code_unless_its_extension_or_name_says_otherwise(self):
        self.commit({"src/a.mts": "x\n", "src/LICENSE": "x\n", "src/BUILD.md": "x\n", "src/go.mod": "x\n",
                     "src/golden.json": "x\n", "src/a_test.go": "x\n", "src/go.sum": "x\n"})
        self.assertEqual(HEADER + "| `src` | 1 | 1 | 0 | 0 | 0 | 0 | 2 | 1 | 1 | 1 |\n"
                         "| total | 1 | 1 | 0 | 0 | 0 | 0 | 2 | 1 | 1 | 1 |\n\n"
                         "## src/a.mts (+1)\n\nAdded: 1\n\n\n"
                         "## Tests\n\n- src/a_test.go (+1), added 1\n\n",
                         self.run_script())

    def test_a_file_an_agent_follows_counts_as_instructions(self):
        self.commit({"skills/review/SKILL.md": "x\n", "skills/review/references/axes.md": "x\n",
                     "skills/review/references/rules.markdown": "x\n", "skills/review/adr/0001-example.md": "x\n",
                     "skills/review/scripts/run.py": "x\n", "AGENTS.md": "x\n", "pkg/CLAUDE.md": "x\n",
                     ".apm/instructions/style.instructions.md": "x\n", ".claude/rules/adr-authoring.md": "x\n",
                     ".claude/agents/reviewer.md": "x\n", ".claude/skills/README.md": "x\n",
                     ".cursor/rules/go.mdc": "x\n",
                     ".cursor/rules/sql.md": "x\n", ".cursor/commands/release.md": "x\n",
                     ".windsurf/rules/go.md": "x\n", ".clinerules/java.md": "x\n", "web/.cursorrules": "x\n",
                     "prompts/review.prompt.md": "x\n", "prompts/review.agent.md": "x\n",
                     "docs/guide.md": "x\n", "billing/rules/pricing.md": "x\n", ".cursor/rules/notes.txt": "x\n"})
        out = self.run_script()
        self.assertIn("| total | 1 | 0 | 18 | 0 | 0 | 0 | 3 | 0 | 0 | 0 |\n", out)
        self.assertIn("## Instructions\n\n- .apm/instructions/style.instructions.md (+1), added 1\n"
                      "- .claude/agents/reviewer.md (+1), added 1\n"
                      "- .claude/rules/adr-authoring.md (+1), added 1\n- .claude/skills/README.md (+1), added 1\n"
                      "- .clinerules/java.md (+1), added 1\n"
                      "- .cursor/commands/release.md (+1), added 1\n- .cursor/rules/go.mdc (+1), added 1\n"
                      "- .cursor/rules/sql.md (+1), added 1\n- .windsurf/rules/go.md (+1), added 1\n"
                      "- AGENTS.md (+1), added 1\n"
                      "- pkg/CLAUDE.md (+1), added 1\n- prompts/review.agent.md (+1), added 1\n"
                      "- prompts/review.prompt.md (+1), added 1\n- skills/review/SKILL.md (+1), added 1\n"
                      "- skills/review/adr/0001-example.md (+1), added 1\n"
                      "- skills/review/references/axes.md (+1), added 1\n"
                      "- skills/review/references/rules.markdown (+1), added 1\n"
                      "- web/.cursorrules (+1), added 1\n\n", out)

    def test_a_document_in_a_directory_of_records_or_named_adr_counts_as_a_decision_record(self):
        self.commit({"docs/decisions/0001-use-postgres.md": "x\n", "architecture/adr/0002-queue.md": "x\n",
                     "docs/ADR-0003-cache.md": "x\n", "docs/ADRCache.md": "x\n", "docs/Adr_4.md": "x\n",
                     "docs/adrian.md": "x\n", "docs/AdrOps.md": "x\n",
                     "adrs/0004-cache.md": "x\n"})
        out = self.run_script()
        self.assertIn("| total | 0 | 0 | 0 | 6 | 0 | 0 | 2 | 0 | 0 | 0 |\n", out)
        self.assertIn("## Decision records\n\n- adrs/0004-cache.md (+1), added 1\n"
                      "- architecture/adr/0002-queue.md (+1), added 1\n"
                      "- docs/ADR-0003-cache.md (+1), added 1\n- docs/ADRCache.md (+1), added 1\n"
                      "- docs/Adr_4.md (+1), added 1\n- docs/decisions/0001-use-postgres.md (+1), added 1\n\n", out)

    def test_a_file_helm_reads_an_image_a_compose_file_and_a_kubernetes_object_count_as_deployment(self):
        license_header = "".join(f"# license line {n}\n" for n in range(10))
        self.commit({"chart/Chart.yaml": "x\n", "chart/values-prod.yaml": "x\n", "chart/templates/_helpers.tpl": "x\n",
                     "chart/templates/NOTES.txt": "x\n", "chart/files/nginx.conf": "x\n", "chart/README.md": "x\n",
                     "Dockerfile": "x\n", "compose.yaml": "x\n", "overlays/prod/Kustomization": "x\n",
                     "k8s/service.yaml": license_header + "apiVersion: v1\nkind: Service\n",
                     "k8s/ingress.json": '{"apiVersion": "networking.k8s.io/v1", "kind": "Ingress"}\n',
                     "schema/service.json": '{"properties": {"apiVersion": {}, "kind": {}}}\n',
                     "k8s/quoted.yaml": '"apiVersion": v1\n"kind": Service\n',
                     "k8s/flow.yaml": '{"apiVersion": "v1", "kind": "Service"}\n',
                     "ci/split.yaml": "apiVersion: v1\n---\nkind: Service\n",
                     "data/deep.json": '{"a": ' * 100000 + "1" + "}" * 100000 + "\n",
                     "k8s/flow-yaml.yaml": "{apiVersion: v1, kind: Service}\n",
                     "chart/Chart.lock": "x\n", "ci/settings.yaml": "key: value\n",
                     "chart/values.schema.json": "{}\n", "chart/.helmignore": "x\n", "chart/crds/crd.yaml": "x: 1\n",
                     "chart/charts/sub/Chart.yaml": "x\n", "Containerfile": "x\n", "Dockerfile.dev": "x\n",
                     "app.dockerfile": "x\n", "docker-compose.yml": "x\n", "base/kustomization.yaml": "x\n",
                     "testdata/k8s/pod.yaml": "apiVersion: v1\nkind: Pod\n", "tests/Dockerfile": "x\n"})
        out = self.run_script()
        self.assertIn("| total | 0 | 3 | 0 | 0 | 34 | 0 | 1 | 2 | 4 | 1 |\n", out)
        self.assertIn("## Tests\n\n- testdata/k8s/pod.yaml (+2), added 1-2\n- tests/Dockerfile (+1), added 1\n\n", out)
        self.assertIn("## Deployment\n\n- Containerfile (+1), added 1\n- Dockerfile (+1), added 1\n"
                      "- Dockerfile.dev (+1), added 1\n- app.dockerfile (+1), added 1\n"
                      "- base/kustomization.yaml (+1), added 1\n- chart/.helmignore (+1), added 1\n"
                      "- chart/Chart.yaml (+1), added 1\n- chart/charts/sub/Chart.yaml (+1), added 1\n"
                      "- chart/crds/crd.yaml (+1), added 1\n"
                      "- chart/files/nginx.conf (+1), added 1\n- chart/templates/NOTES.txt (+1), added 1\n"
                      "- chart/templates/_helpers.tpl (+1), added 1\n- chart/values-prod.yaml (+1), added 1\n"
                      "- chart/values.schema.json (+1), added 1\n"
                      "- compose.yaml (+1), added 1\n- docker-compose.yml (+1), added 1\n"
                      "- k8s/flow-yaml.yaml (+1), added 1\n"
                      "- k8s/flow.yaml (+1), added 1\n"
                      "- k8s/ingress.json (+1), added 1\n- k8s/quoted.yaml (+2), added 1-2\n"
                      "- k8s/service.yaml (+12), added 1-12\n"
                      "- overlays/prod/Kustomization (+1), added 1\n\n", out)

    def test_an_api_description_by_its_top_level_keys_and_a_schema_by_its_extension_count_as_api_contracts(self):
        self.commit({"api/openapi.yaml": "openapi: 3.0.3\ninfo:\n  title: Users\n",
                     "api/swagger.json": '{"swagger": "2.0", "info": {"title": "Users"}}\n',
                     "api/events.yaml": '"asyncapi": 3.0.0\n"info": {}\n',
                     "proto/user.proto": "x\n", "schema.graphql": "x\n", "schema.graphqls": "x\n", "user.avsc": "{}\n",
                     "config/app.yaml": "swagger:\n  enabled: true\n", "config/nested.yaml": "info:\n  openapi: 3\n"})
        out = self.run_script()
        self.assertIn("| total | 0 | 0 | 0 | 0 | 0 | 10 | 0 | 0 | 4 | 0 |\n", out)
        self.assertIn("## API contracts\n\n- api/events.yaml (+2), added 1-2\n- api/openapi.yaml (+3), added 1-3\n"
                      "- api/swagger.json (+1), added 1\n- proto/user.proto (+1), added 1\n"
                      "- schema.graphql (+1), added 1\n- schema.graphqls (+1), added 1\n"
                      "- user.avsc (+1), added 1\n\n", out)

    def test_a_file_in_a_test_directory_counts_as_a_test_whatever_its_format(self):
        self.commit({"src/test/resources/dump.txt": "x\n", "src/test/resources/app.yaml": "x: 1\n",
                     "tests/fixtures/page.md": "x\n", "chart/Chart.yaml": "x\n",
                     "chart/tests/deployment_test.yaml": "x: 1\n", "docs/page.md": "x\n",
                     "spec/users.yaml": "openapi: 3.1.0\ninfo: {}\n", "testdata/user.proto": "x\n",
                     "tests/fixtures/sample/gradlew": "#!/bin/sh\n"})
        out = self.run_script()
        self.assertIn("| total | 0 | 7 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 1 |\n", out)
        self.assertIn("## Tests\n\n- chart/tests/deployment_test.yaml (+1), added 1\n"
                      "- spec/users.yaml (+2), added 1-2\n"
                      "- src/test/resources/app.yaml (+1), added 1\n- src/test/resources/dump.txt (+1), added 1\n"
                      "- testdata/user.proto (+1), added 1\n- tests/fixtures/page.md (+1), added 1\n\n", out)

    def test_a_test_like_file_name_marks_a_test_only_where_no_extension_or_name_rule_matches(self):
        self.commit({"src/FooTest.java": "x\n", "src/a_test.go": "x\n", "docs/AUDIT.md": "x\n",
                     "docs/ApiSpec.md": "x\n", "src/main/resources/applicationTest.yaml": "x: 1\n",
                     "k8s/serviceTest.yaml": "apiVersion: v1\nkind: Service\n"})
        out = self.run_script()
        self.assertIn("| total | 0 | 2 | 0 | 0 | 2 | 0 | 2 | 0 | 1 | 0 |\n", out)

    def test_a_build_script_is_code_its_wrapper_generated_a_helmfile_deployment_and_a_diagram_docs(self):
        self.commit({"build.gradle": "x\n", "settings.gradle.kts": "x\n", "pom.xml": "x\n", "gradlew": "#!/bin/sh\n",
                     "gradlew.bat": "x\n", "mvnw": "#!/bin/sh\n", "mvnw.cmd": "x\n",
                     "build-logic/src/main/kotlin/Toolchain.kt": "x\n", "scripts/check.main.kts": "x\n",
                     "deploy/helmfile.yaml": "x\n", "deploy/values/app.yaml.gotmpl": "x\n",
                     "deploy/notes.gotmpl": "x\n", "docs/flow.drawio": "x\n", "docs/sequence.puml": "x\n"})
        out = self.run_script()
        self.assertIn("| total | 5 | 0 | 0 | 0 | 2 | 0 | 2 | 0 | 1 | 4 |\n", out)
        self.assertEqual(["## build-logic/src/main/kotlin/Toolchain.kt (+1)", "## build.gradle (+1)",
                          "## deploy/notes.gotmpl (+1)", "## scripts/check.main.kts (+1)",
                          "## settings.gradle.kts (+1)", "## Deployment"],
                         [line for line in out.splitlines() if line.startswith("## ")])

    def test_a_file_that_holds_the_commands_of_a_build_or_a_ci_run_counts_as_code_whatever_its_extension(self):
        self.commit({".github/workflows/ci.yml": "x: 1\n", ".github/actions/setup/action.yaml": "x: 1\n",
                     "action.yml": "x: 1\n", ".gitlab-ci.yml": "x: 1\n", ".gitlab/ci/test.yml": "x: 1\n",
                     ".circleci/config.yml": "x: 1\n", "azure-pipelines.yml": "x: 1\n", "native/CMakeLists.txt": "x\n",
                     "build.xml": "<project/>\n", ".github/dependabot.yml": "x: 1\n",
                     ".github/workflows/README.md": "x\n", "tests/action.yml": "x: 1\n", "notes.txt": "x\n",
                     "app.xml": "<app/>\n"})
        out = self.run_script()
        self.assertIn("| total | 9 | 1 | 0 | 0 | 0 | 0 | 2 | 0 | 2 | 0 |\n", out)
        self.assertEqual(["## .circleci/config.yml (+1)", "## .github/actions/setup/action.yaml (+1)",
                          "## .github/workflows/ci.yml (+1)", "## .gitlab-ci.yml (+1)", "## .gitlab/ci/test.yml (+1)",
                          "## action.yml (+1)", "## azure-pipelines.yml (+1)", "## build.xml (+1)",
                          "## native/CMakeLists.txt (+1)", "## Tests"],
                         [line for line in out.splitlines() if line.startswith("## ")])

    def test_a_ci_or_build_file_of_another_tool_counts_as_code_by_its_name(self):
        paths = ["Taskfile.yml", "taskfile.dist.yaml", ".tekton/run.yaml", "cloudbuild.yaml", "buildspec.yml",
                 ".appveyor.yml", "appveyor.yml", ".gitlab-ci-build.yml"]
        self.commit({path: "apiVersion: v1\nkind: Run\n" for path in paths})
        self.assertEqual([f"## {path} (+2)" for path in sorted(paths)],
                         [line for line in self.run_script().splitlines() if line.startswith("## ")])

    def test_a_chart_template_with_the_name_of_a_ci_or_build_file_counts_as_deployment(self):
        self.commit({"chart/Chart.yaml": "name: x\n", "chart/templates/action.yml": "x: 1\n",
                     "chart/files/build.xml": "<x/>\n", "chart/action.yml": "x: 1\n"})
        out = self.run_script()
        self.assertIn("| total | 1 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |\n", out)
        self.assertIn("## chart/action.yml (+1)\n", out)

    def test_a_deleted_ci_workflow_is_listed_as_code(self):
        self.rebase_on_head({".github/workflows/ci.yml": "x: 1\n"})
        self.commit({".github/workflows/ci.yml": None})
        self.assertIn("## Deleted\n\n- .github/workflows/ci.yml (code)\n\n", self.run_script())

    def test_a_chart_at_the_root_leaves_the_code_beside_it_as_code(self):
        self.commit({"Chart.yaml": "x\n", "templates/deployment.yaml": "x\n", "src/main.go": "x\n",
                     "src/main_test.go": "x\n"})
        self.assertIn("| total | 1 | 1 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |\n", self.run_script())

    def test_a_file_with_no_extension_and_no_shebang_counts_as_data_where_it_fits_in_ten_lines(self):
        ten_lines = "".join(f"pkg{n}\n" for n in range(10))
        self.commit({"bin/tool": "#!/bin/sh\necho\n", "Jenkinsfile": "pipeline {}\n", "Makefile": "all:\n",
                     "justfile": "build:\n", "GNUmakefile": "all:\n", "tests/Makefile": "all:\n",
                     "tests/head": "7463fb4b6fd22662df5a220d656fb5f5d0ca9b37\n",
                     "tests/run": "#!/bin/sh\n", "cases/one/skills": ten_lines,
                     "SConstruct": ten_lines + "Program('hello.c')\n"})
        out = self.run_script()
        self.assertIn("| total | 17 | 3 | 0 | 0 | 0 | 0 | 0 | 10 | 0 | 0 |\n", out)
        self.assertEqual(["## GNUmakefile (+1)", "## Jenkinsfile (+1)", "## Makefile (+1)", "## SConstruct (+11)",
                          "## bin/tool (+2)", "## justfile (+1)", "## Tests"],
                         [line for line in out.splitlines() if line.startswith("## ")])

    def test_a_rename_into_or_out_of_instructions_is_listed_with_its_other_path(self):
        self.rebase_on_head({"guide.md": "a guide\n", "AGENTS.md": "the rules\n",
                             "notes.md": "one\ntwo\nthree\nfour\nfive\n"})
        self.commit({"guide.md": None, "AGENTS.md": None, "notes.md": None, "pkg/AGENTS.md": "a guide\n",
                     "docs/rules.md": "the rules\n", "lib/CLAUDE.md": "one\ntwo\nthree\nfour\nfive\nsix\n"})
        out = self.run_script()
        self.assertIn("## Instructions\n\n- lib/CLAUDE.md (+1), added 6, renamed from notes.md\n"
                      "- pkg/AGENTS.md (+0), renamed from guide.md\n\n", out)
        self.assertIn("## Deleted\n\n- AGENTS.md (instructions), renamed to docs/rules.md\n\n", out)

    def test_a_renamed_code_file_is_listed_as_deleted_with_its_new_path(self):
        self.rebase_on_head({"scripts/gen.py": "print(1)\n", "run.sh": "python3 scripts/gen.py\n"})
        self.commit({"scripts/gen.py": None, "tools/gen.py": "print(1)\n"})
        out = self.run_script()
        self.assertIn("## Deleted\n\n- scripts/gen.py (code), renamed to tools/gen.py\n\n", out)

    def test_a_path_takes_its_skill_and_chart_directories_from_its_own_revision(self):
        self.rebase_on_head({"old/SKILL.md": "the old skill\n", "new/notes.md": "some notes\n",
                             "deploy/templates/svc.yaml": "x: 1\n"})
        self.commit({"old/SKILL.md": None, "old/guide.md": "a guide\n", "new/notes.md": None,
                     "new/SKILL.md": "the new skill\n", "deploy/templates/svc.yaml": None,
                     "deploy/Chart.yaml": "name: deploy\n"})
        out = self.run_script()
        self.assertIn("| total | 0 | 0 | 1 | 0 | 1 | 0 | 1 | 0 | 0 | 0 |\n", out)
        self.assertIn("## Deleted\n\n- deploy/templates/svc.yaml (config)\n- new/notes.md (docs)\n"
                      "- old/SKILL.md (instructions)\n\n", out)

    def test_a_deleted_file_takes_the_attributes_of_the_merge_base(self):
        self.rebase_on_head({".gitattributes": "gen/** linguist-generated\n", "gen/model.py": "x = 1\n"})
        self.commit({".gitattributes": None, "gen/model.py": None})
        self.assertIn("## Deleted\n\n- .gitattributes (config)\n- gen/model.py (generated or lock)\n\n",
                      self.run_script())

    def test_a_file_marked_generated_by_its_header_or_an_attribute_does_not_count_as_code(self):
        self.commit({".gitattributes": "gen/** linguist-generated\n", "gen/model.py": "x = 1\n",
                     "api/user.pb.go": "// Code generated by protoc-gen-go. DO NOT EDIT.\npackage api\n",
                     "web/schema.ts": "// @generated\nexport {}\n", "src/main.go": "package main\n"})
        self.assertIn("| total | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 5 |\n", self.run_script())

    def test_a_file_that_only_the_change_marks_as_generated_is_listed_with_the_kind_it_has_without_the_mark(self):
        self.rebase_on_head({"src/auth.py": "x = 1\n", "src/header.py": "x = 1\n", "src/old.py": "x = 1\ny = 2\n"})
        self.commit({".gitattributes": "src/auth.py linguist-generated\ndocs/** linguist-generated\n"
                                       "src/new.py linguist-generated\n",
                     "src/auth.py": "x = 1\ny = 2\n", "src/header.py": "# @generated\nx = 1\n",
                     "src/old.py": None, "src/new.py": "x = 1\ny = 2\n", "docs/api.md": "x\n",
                     "api/user.pb.go": "// Code generated by protoc-gen-go. DO NOT EDIT.\npackage api\n"})
        out = self.run_script()
        self.assertIn("| total | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 5 |\n", out)
        self.assertEqual("- api/user.pb.go (code) (+2), added 1-2\n- docs/api.md (docs) (+1), added 1\n"
                         "- src/auth.py (code) (+1), added 2\n- src/header.py (code) (+1), added 1\n"
                         "- src/new.py (code) (+0), renamed from src/old.py\n",
                         out.partition("## Marked generated by this change\n\n")[2].partition("\n## ")[0])

    def commit_marked_files(self):
        """Commit files that only this change marks as generated: two of code, one of them protobuf output, and a page."""
        self.commit({"src/auth.py": "# @generated\nx = 1\n", "docs/api.md": "<!-- @generated -->\n",
                     "api/user.proto": "syntax = 'proto3';\n",
                     "api/user.pb.go": "// Code generated by protoc-gen-go. DO NOT EDIT.\npackage api\n"})

    def test_an_ignored_mark_leaves_the_file_the_kind_it_has_without_it(self):
        self.commit_marked_files()
        out = self.run_script("--ignore-mark", "src/auth.py", "--ignore-mark", "docs/api.md")
        self.assertIn("| total | 2 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 2 |\n", out)
        self.assertIn("## src/auth.py (+2)\n\nAdded: 1-2\n", out)
        self.assertIn("## Marked generated by this change\n\n- api/user.pb.go (code) (+2), added 1-2\n\n"
                      "## Generator not shown\n\n- docs/api.md (docs) (+1), added 1\n"
                      "- src/auth.py (code) (+2), added 1-2\n\n", out)

    def test_unread_py_counts_the_lines_of_a_file_whose_mark_is_ignored(self):
        self.commit_marked_files()
        work = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, work)
        with open(os.path.join(work, "map.md"), "w") as fh:
            fh.write(self.run_script("--ignore-mark", "src/auth.py"))
        unread = subprocess.run([sys.executable, os.path.join(os.path.dirname(SCRIPT), "unread.py"), "--map",
                                 os.path.join(work, "map.md"), "--coverage", work, "--axis", "correctness"],
                                capture_output=True, text=True, check=True).stdout
        self.assertIn("| correctness | 2 | 0 | 0 | 2 (100%) (no coverage) |\n", unread)
        self.assertIn("- src/auth.py (2 unread): unread 1-2\n", unread)

    def test_a_mark_to_ignore_that_the_change_did_not_add_is_an_error(self):
        self.rebase_on_head({"gen/a.py": "# @generated\n"})
        self.commit({"gen/a.py": "# @generated\nx = 1\n", "src/b.py": "x = 1\n"})
        for path in ("gen/a.py", "src/b.py", "src/missing.py"):
            with self.subTest(path):
                result = subprocess.run([sys.executable, SCRIPT, "--diff-base", self.base, "--repo", self.repo,
                                         "--ignore-mark", path], capture_output=True, text=True)
                self.assertEqual((2, ""), (result.returncode, result.stdout))
                self.assertIn(path, result.stderr)

    def test_a_file_that_the_merge_base_marks_as_generated_is_not_listed(self):
        body = "".join(f"x{n} = {n}\n" for n in range(9))
        self.rebase_on_head({".gitattributes": "gen/** linguist-generated\n", "api/a.go": "// @generated\nx\n",
                             "api/moved.go": "// @generated\n" + body, "gen/away.py": body})
        self.commit({"gen/new.py": "x = 1\n", "api/a.go": "// @generated\ny\n", "api/moved.go": None,
                     "api/v2/moved.go": "// @generated\n" + body + "y = 1\n", "gen/away.py": None,
                     "out/away.py": "# @generated\n" + body, "yarn.lock": "x\n"})
        out = self.run_script()
        self.assertIn("| total | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 |\n", out)
        self.assertNotIn("## Marked generated by this change", out)

    def test_a_file_whose_mark_the_change_removes_counts_as_code(self):
        self.rebase_on_head({".gitattributes": "gen/** linguist-generated\n", "gen/model.py": "x = 1\n"})
        self.commit({".gitattributes": "", "gen/model.py": "x = 1\ny = 2\n"})
        self.assertIn("## gen/model.py (+1)\n", self.run_script())

    def test_a_binary_file_a_symlink_and_a_submodule_are_listed_as_skipped(self):
        with open(os.path.join(self.repo, "logo.png"), "wb") as fh:
            fh.write(b"\x89PNG\0")
        os.symlink("logo.png", os.path.join(self.repo, "link"))
        self.git("update-index", "--add", "--cacheinfo", "160000," + "1" * 40 + ",sub")
        self.git("add", "logo.png", "link")
        self.git("commit", "-q", "-m", "change")
        self.assertEqual(HEADER + "| total | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |\n\n"
                         "## Skipped\n\n- link (symlink)\n- logo.png (binary)\n- sub (submodule)\n",
                         self.run_script())

    def test_a_deleted_file_is_classified_after_a_large_file_and_a_submodule_before_it(self):
        self.rebase_on_head({"a-large.txt": "x" * (1 << 20) + "\nmore\n",
                             "k8s/service.yaml": "apiVersion: v1\nkind: Service\n"})
        self.git("update-index", "--add", "--cacheinfo", "160000," + "1" * 40 + ",b sub")
        self.git("commit", "-q", "-m", "submodule")
        self.base = self.git("rev-parse", "HEAD").strip()
        self.git("rm", "-q", "--cached", "b sub")
        self.commit({"a-large.txt": None, "k8s/service.yaml": None})
        self.assertIn("- k8s/service.yaml (deployment)\n", self.run_script())

    def test_a_deleted_file_takes_the_kind_it_had_where_the_change_starts(self):
        self.rebase_on_head({"skills/old/SKILL.md": "x\n", "skills/old/references/rules.md": "x\n",
                             "k8s/service.yaml": "apiVersion: v1\nkind: Service\n", "head": "7463fb4\n"})
        fork = self.base
        self.commit({"skills/old/SKILL.md": None, "skills/old/references/rules.md": None, "k8s/service.yaml": None,
                     "head": None})
        change = self.git("rev-parse", "HEAD").strip()
        # The base branch drops the manifest after the fork, so only the merge base still holds its text.
        self.git("checkout", "-q", "-b", "upstream", fork)
        self.commit({"k8s/service.yaml": None})
        self.base = self.git("rev-parse", "HEAD").strip()
        self.git("checkout", "-q", change)
        self.assertIn("## Deleted\n\n- head (data)\n- k8s/service.yaml (deployment)\n"
                      "- skills/old/SKILL.md (instructions)\n- skills/old/references/rules.md (instructions)\n\n",
                      self.run_script())

    def test_a_file_that_only_removes_lines_is_listed(self):
        self.rebase_on_head({"a.py": "a\nb\nc\n", "b_test.py": "a\nb\n"})
        self.commit({"a.py": "a\n", "b_test.py": "a\n"})
        self.assertEqual(HEADER + "| `.` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |\n"
                         "| total | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |\n\n"
                         "## a.py (+0)\n\nAdded: none (removes 2 lines)\n\n\n"
                         "## Tests\n\n- b_test.py (+0), removes 1 line\n\n",
                         self.run_script())

    def test_an_external_diff_driver_does_not_hide_the_hunks(self):
        self.rebase_on_head({"a.py": "a\n"})
        self.git("config", "diff.external", "true")
        with open(os.path.join(self.repo, ".git", "info", "attributes"), "w") as fh:
            fh.write("*.py diff=upper\n")
        self.git("config", "diff.upper.textconv", "tr a-z A-Z")
        self.commit({"a.py": "a\nb\n"})
        self.assertIn("## a.py (+1)\n\nAdded: 2\n", self.run_script())

    def test_a_deleted_file_is_listed_with_its_kind_and_an_excluded_path_is_left_out(self):
        self.rebase_on_head({"bin/run": "#!/bin/sh\n", "docs/old.md": "x\n", "vendor/lib.py": "x\n"})
        self.commit({"bin/run": None, "docs/old.md": None, "vendor/lib.py": "x\ny\n"})
        self.assertEqual(HEADER + "| total | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |\n\n"
                         "## Deleted\n\n- bin/run (code)\n- docs/old.md (docs)\n\n",
                         self.run_script("--exclude", "vendor"))

    def test_a_declaration_is_used_where_sb_callers_finds_a_call_with_it_as_the_only_candidate(self):
        self.commit({"lib.go": "x\n", "direct.go": "x\n", "typed.go": "x\n", "ambiguous.go": "x\n",
                     "lib_test.go": "x\n", "suffix.go": "x\n"})
        sb = """import json, sys
if sys.argv[1] == "map":
    decl = {"kind": "function", "name": "label", "start_line": 1, "end_line": 1}
    print(json.dumps({"files": [{"path": p, "declarations": [decl] if p == "lib.go" else []}
                                for p in sys.argv[4:]]}))
elif sys.argv[5] == "label":
    print(json.dumps({"matches": [{"file": "direct.go", "target": "lib.go::label"},
                                  {"file": "lib_test.go", "target": "lib.go::label"},
                                  {"file": "suffix.go", "target": "sub/lib.go::label"}],
                      "unattributed_total": 3, "unattributed": [
        {"file": "typed.go", "candidates": ["lib.go::label"]},
        {"file": "ambiguous.go", "candidates": ["lib.go::label", "other.go::label"]}]}))
"""
        out = self.run_script(sb=sb)
        self.assertIn("- function `label` lines 1-1: used in {direct.go, lib_test.go, typed.go};"
                      " 2 calls sb did not attribute\n", out)
        self.assertIn("- lib_test.go (+1), added 1: uses declarations of lib.go\n", out)

    def test_a_declaration_is_used_only_in_the_files_the_change_touches(self):
        self.rebase_on_head({"old.go": "x\n"})
        self.commit({"lib.go": "x\n", "new.go": "x\n"})
        self.assertIn("- function `label` lines 1-1: used in new.go\n",
                      self.run_script(sb=label_sb("lib.go", ["new.go", "old.go"])))

    def used_in(self, declaring, callers):
        """Commit the files and return what the map prints as the users of the declaration."""
        self.commit({path: "x\n" for path in (declaring, *callers)})
        return re.search("used in (.*)", self.run_script(sb=label_sb(declaring, callers))).group(1)

    def test_twelve_files_that_use_a_declaration_are_all_named(self):
        self.assertEqual("{u01.go, u02.go, u03.go, u04.go, u05.go, u06.go, u07.go, u08.go, u09.go, u10.go, u11.go, "
                         "u12.go}", self.used_in("lib.go", [f"u{n:02}.go" for n in range(1, 13)]))

    def test_the_files_past_the_twelfth_that_use_a_declaration_are_counted(self):
        self.assertEqual("{u01.go, u02.go, u03.go, u04.go, u05.go, u06.go, u07.go, u08.go, u09.go, u10.go, u11.go, "
                         "u12.go} and 1 more", self.used_in("lib.go", [f"u{n:02}.go" for n in range(1, 14)]))

    def test_the_files_of_one_directory_that_use_a_declaration_are_joined_under_it(self):
        self.assertEqual("cmd/{a.go, b.go}; web/c.go",
                         self.used_in("lib/label.go", ["cmd/a.go", "cmd/b.go", "web/c.go"]))

    @unittest.skipUnless(shutil.which("sb"), "sb (ast-bro) is not installed")
    def test_the_installed_sb_finds_the_caller_of_a_declaration(self):
        self.commit({"lib.py": "def label(n):\n    return str(n)\n",
                     "use.py": "from lib import label\n\n\ndef show():\n    return label(1)\n"})
        out = self.run_script(sb=f"import os, sys\nos.execv({shutil.which('sb')!r}, ['sb', *sys.argv[1:]])\n")
        self.assertIn("- function `label` lines 1-2: used in use.py\n", out)

    def test_declarations_of_files_past_the_first_sb_batch_are_listed(self):
        self.commit({f"f{n:03}.go": "x\n" for n in range(201)})
        sb = """import json, sys
if sys.argv[1] == "map":
    print(json.dumps({"files": [{"path": p, "declarations": [
        {"kind": "field", "name": "N" + p[1:4], "start_line": 1, "end_line": 1}]} for p in sys.argv[4:]]}))
"""
        self.assertEqual([f"N{n:03}" for n in range(201)],
                         re.findall(r"^- field `(N\d+)` lines 1-1$", self.run_script(sb=sb), re.M))

    def test_a_map_without_declarations_says_that_sb_is_missing(self):
        self.commit({"lib.go": "x\n"})
        out, err = self.run_script(stderr=True)
        self.assertIn("## lib.go (+1)\n\nAdded: 1\n\n\n", out)
        self.assertIn("sb is not on PATH", err)

    def test_a_type_is_used_where_its_members_are_called_or_it_is_constructed_and_a_field_is_not_looked_up(self):
        self.commit({"cart.go": "x\n", "use.go": "x\n", "build.go": "x\n", "impl.go": "x\n", "fail.go": "x\n"})
        sb = """import json, os, sys
with open(os.path.join(os.path.dirname(sys.argv[0]), "calls.log"), "a") as log:
    log.write(" ".join(sys.argv[1:]) + "\\n")
def decl(kind, name, children=()):
    return {"kind": kind, "name": name, "start_line": 1, "end_line": 1, "children": list(children)}
if sys.argv[1] == "map":
    files = {"cart.go": [decl("namespace", "shop", [decl("namespace", "inner", [
                 decl("field", "Max"),
                 decl("struct", "Cart", [decl("method", "Add"), decl("field", "items")])])])],
             "fail.go": [decl("function", "Broken")]}
    print(json.dumps({"files": [{"path": p, "declarations": files.get(p, [])} for p in sys.argv[4:]]}))
    sys.exit()
own = sys.argv[3] + "::"
found = {"matches": [], "types": [], "unattributed": []}
if sys.argv[5] == "Cart":
    found["types"] = [{"qn": own + "shop::Cart", "constructions": [{"file": "build.go"}],
                       "implementations": [{"file": "impl.go"}]}]
elif sys.argv[5] == "Add":
    found["matches"] = [{"file": "use.go", "target": own + "shop::Cart::Add"}]
elif sys.argv[5] == "Broken":
    print(json.dumps({"schema": "ast-bro.error.v1", "kind": "symbol_not_found"}))
    sys.exit(2)
print(json.dumps(found))
"""
        out, err = self.run_script(sb=sb, stderr=True)
        self.assertIn("- field `Max` lines 1-1\n- struct `Cart` lines 1-1: used in {build.go, impl.go, use.go}\n", out)
        self.assertIn("- function `Broken` lines 1-1: sb callers failed\n", out)
        self.assertIn("sb callers failed for 1 declarations", err)
        with open(os.path.join(self.sb_dir, "calls.log")) as fh:
            calls = [line.split() for line in fh]
        looked_up = [c[c.index("--symbol") + 1] for c in calls if c[0] == "callers"]
        self.assertEqual("Cart", looked_up[0], "the first lookup, which builds the index, skips the field")
        self.assertEqual(["Add", "Broken", "Cart"], sorted(looked_up))

    def test_a_failed_sb_map_leaves_the_map_without_declarations_and_says_so(self):
        self.commit({"lib.go": "x\n"})
        out, err = self.run_script(sb="import sys\nprint('boom')\nsys.exit(3)\n", stderr=True)
        self.assertIn("## lib.go (+1)\n\nAdded: 1\n\n\n", out)
        self.assertEqual("code-map: sb map exited with 3; the map has no declarations\n", err)

    def test_a_failed_sb_map_is_reported_with_every_line_sb_wrote_to_stderr(self):
        self.commit({"lib.go": "x\n"})
        _, err = self.run_script(stderr=True, sb="import sys\nsys.exit('warning: old index\\nerror: index is locked')\n")
        self.assertEqual("code-map: sb map exited with 1; the map has no declarations\n"
                         "warning: old index\nerror: index is locked\n", err)


if __name__ == "__main__":
    unittest.main()
