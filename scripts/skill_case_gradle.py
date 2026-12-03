"""Run changed Java test classes and summarize their Gradle XML reports."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from xml.etree import ElementTree

from skill_tree import Refusal


def read_gradle_config(path: Path) -> dict[str, str]:
    try:
        config = json.loads(path.read_bytes())
    except (OSError, ValueError) as error:
        raise Refusal(f"Cannot read Gradle test settings in {path} ({error})") from None
    fields = {"task", "sources", "reports"}
    if not isinstance(config, dict) or set(config) != fields or not all(
        isinstance(value, str) and value for value in config.values()
    ):
        raise Refusal(f"{path} must define task, sources, and reports as nonempty strings")
    for key in ("sources", "reports"):
        directory = Path(config[key])
        if directory.is_absolute() or directory == Path(".") or ".." in directory.parts:
            raise Refusal(f"{key} in {path} must name a directory below the repository root")
        config[key] = directory.as_posix()
    if config["task"].startswith("-"):
        raise Refusal(f"task in {path} must name a Gradle task")
    return config


class GradleTests:
    def __init__(self, work: Path, paths: list[str], config: dict[str, str]):
        self.work = work
        self.session = work / "session"
        self.task = config["task"]
        self.reports = self.session / config["reports"]
        sources = config["sources"].rstrip("/") + "/"
        self.classes = [
            path[len(sources):-len(".java")].replace("/", ".")
            for path in paths if path.startswith(sources) and path.endswith(".java")
        ]

    def run(self, label: str) -> str:
        if not self.classes:
            return f"on the {label}: no test class changed\n"
        if self.reports.exists():
            if self.reports != self.reports.resolve():
                raise Refusal(f"{self.reports} must be a directory without symlinks before clearing test reports")
            shutil.rmtree(self.reports)
        log = self.work / f"build-{label}.log"
        filters = [item for name in self.classes for item in ("--tests", name)]
        with log.open("wb") as stream:
            result = subprocess.run(
                ["./gradlew", self.task, "--rerun", "--quiet", *filters],
                cwd=self.session, stdout=stream, stderr=subprocess.STDOUT,
            )
        return self.summarize(label, result.returncode, log)

    def summarize(self, label: str, status: int, log: Path) -> str:
        ran, failed = 0, []
        for name in self.classes:
            report = self.reports / f"TEST-{name}.xml"
            if not report.is_file():
                continue
            for test in ElementTree.parse(report).iter("testcase"):
                ran += 1
                if test.find("failure") is not None or test.find("error") is not None:
                    failed.append(f"{name.rsplit('.', 1)[-1]}.{test.get('name')}")
        if ran == 0:
            errors = [line.rstrip() for line in log.read_text(errors="replace").splitlines()
                      if "error:" in line or "FAILURE" in line]
            return (f"on the {label}: no test report was written, and the build exited with {status}\n"
                    + "".join(f"  {line}\n" for line in errors[:10]))
        if status != 0 and not failed:
            return f"on the {label}: {ran} tests ran and none failed, but the build exited with {status}; see the build log\n"
        return f"on the {label}: {ran} tests ran, {len(failed)} failed\n" + "".join(f"  {test}\n" for test in failed)
