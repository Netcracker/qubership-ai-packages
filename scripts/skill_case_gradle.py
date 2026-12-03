"""Run selected Java test classes and summarize their Gradle XML reports."""

from __future__ import annotations

import errno
import json
import shutil
import stat
import subprocess
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree

from skill_tree import Refusal


@dataclass(frozen=True)
class GradleConfig:
    task: str
    sources: str
    reports: str
    source_suffix: str
    always_run: tuple[str, ...]


def read_gradle_config(path: Path) -> GradleConfig:
    try:
        config = json.loads(path.read_bytes())
    except (OSError, ValueError) as error:
        raise Refusal(f"Cannot read Gradle test settings in {path} ({error})") from None
    required = {"task", "sources", "reports"}
    if not isinstance(config, dict) or not all(isinstance(config.get(key), str) and config[key] for key in required):
        raise Refusal(f"{path} must define task, sources, and reports as nonempty strings")
    unknown = config.keys() - required - {"source_suffix", "always_run"}
    if unknown:
        raise Refusal(f"{path} has unknown Gradle settings: {', '.join(sorted(unknown))}")
    for key in ("sources", "reports"):
        directory = Path(config[key])
        if directory.is_absolute() or directory == Path(".") or ".." in directory.parts:
            raise Refusal(f"{key} in {path} must name a directory below the repository root")
        config[key] = directory.as_posix()
    if not config["task"].strip() or config["task"].startswith("-"):
        raise Refusal(f"task in {path} must name a Gradle task, such as :nullaway:test.")
    suffix = config.get("source_suffix", ".java")
    if not isinstance(suffix, str) or not suffix.endswith(".java") or "/" in suffix:
        raise Refusal(f"source_suffix in {path} must be a Java file suffix, such as Test.java.")
    always_run = config.get("always_run", [])
    if not isinstance(always_run, list) or not all(
        isinstance(name, str) and all(part.replace("$", "_").isidentifier() for part in name.split("."))
        for name in always_run
    ):
        raise Refusal(f"always_run in {path} must list Java class names, such as org.example.ValidatorTest.")
    return GradleConfig(config["task"], config["sources"], config["reports"], suffix, tuple(always_run))


class GradleTests:
    def __init__(self, work: Path, paths: list[str], config: GradleConfig):
        self.work = work
        self.session = work / "session"
        self.task = config.task
        self.reports = self.session / config.reports
        sources = config.sources + "/"
        changed = {
            path[len(sources):-len(".java")].replace("/", ".")
            for path in paths if path.startswith(sources) and path.endswith(config.source_suffix)
        }
        self.classes = sorted(changed.union(config.always_run))

    def run(self, label: str) -> str:
        if not self.classes:
            return f"on the {label}: no test class changed\n"
        try:
            self.clear_reports()
        except (OSError, Refusal) as error:
            return f"on the {label}: Gradle skipped because clearing test reports failed.\n  {error}\n"
        log = self.work / f"build-{label}.log"
        filters = [item for name in self.classes for item in ("--tests", name)]
        with log.open("wb") as stream:
            try:
                status = subprocess.run(
                    ["./gradlew", self.task, "--rerun", "--quiet", *filters],
                    cwd=self.session, stdout=stream, stderr=subprocess.STDOUT,
                ).returncode
            except OSError as error:
                status = 127 if error.errno == errno.ENOENT else 126
                detail = f"Cannot start ./gradlew in {self.session} ({error.strerror})\n"
                stream.write(detail.encode("utf-8", errors="backslashreplace"))
        return self.summarize(label, status, log)

    def clear_reports(self) -> None:
        try:
            mode = self.reports.lstat().st_mode
        except (FileNotFoundError, NotADirectoryError):
            pass
        else:
            parent = self.reports.parent
            if parent != parent.resolve():
                raise Refusal(f"{parent} must be a directory without symlinks before clearing test reports")
            if stat.S_ISDIR(mode):
                shutil.rmtree(self.reports)
            else:
                self.reports.unlink()

    def summarize(self, label: str, status: int, log: Path) -> str:
        ran, failed = 0, []
        report_errors = []
        for name in self.classes:
            report = self.reports / f"TEST-{name}.xml"
            location = report.relative_to(self.session)
            try:
                try:
                    mode = report.lstat().st_mode
                except FileNotFoundError:
                    continue
                if stat.S_ISLNK(mode):
                    mode = report.stat().st_mode
                if not stat.S_ISREG(mode):
                    report_errors.append(f"Cannot read Gradle test report {location} (expected a regular file)")
                    continue
                tests = ElementTree.parse(report)
            except (OSError, ElementTree.ParseError, LookupError, ValueError) as error:
                report_errors.append(f"Cannot read Gradle test report {location} ({error})")
                continue
            for test in tests.iter("testcase"):
                ran += 1
                if test.find("failure") is not None or test.find("error") is not None:
                    failed.append(f"{name.rsplit('.', 1)[-1]}.{test.get('name')}")

        if ran:
            summary = f"on the {label}: {ran} tests ran, {len(failed)} failed\n"
        else:
            summary = f"on the {label}: no test results were available\n"
        details = []
        if status != 0 or report_errors or not ran:
            details.append(f"Gradle exited with {status}.")
        details.extend(failed)
        details.extend(report_errors)
        if status != 0 or report_errors:
            details.extend(log.read_text(errors="replace").splitlines())
        return summary + "".join(f"  {line}\n" for line in details)
