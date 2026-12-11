#!/usr/bin/env python3
"""Builds the repositories of three final-review cases; run from an empty directory.

Writes <case>/<name>.fast-export and prints the SHAs each case needs.
"""
import os
import subprocess
import textwrap

ROOT = os.path.abspath('.')


class Repo:
    def __init__(self, name):
        self.dir = os.path.join(ROOT, 'build', name)
        self.n = 0
        subprocess.run(['git', 'init', '-q', '-b', 'main', self.dir], check=True)

    def w(self, path, text):
        p = os.path.join(self.dir, path)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8') as f:
            f.write(textwrap.dedent(text).lstrip('\n'))

    def commit(self, msg):
        self.n += 1
        date = f'2026-11-{self.n:02d}T10:00:00Z'
        env = dict(os.environ, GIT_AUTHOR_NAME='Case Author', GIT_AUTHOR_EMAIL='case@example.invalid',
                   GIT_COMMITTER_NAME='Case Author', GIT_COMMITTER_EMAIL='case@example.invalid',
                   GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
        subprocess.run(['git', '-C', self.dir, 'add', '-A'], check=True)
        subprocess.run(['git', '-C', self.dir, '-c', 'commit.gpgSign=false', 'commit', '-q', '-m', msg],
                       check=True, env=env)
        return self.git('rev-parse', 'HEAD')

    def git(self, *a):
        return subprocess.run(['git', '-C', self.dir, *a], check=True, capture_output=True, text=True).stdout.strip()

    def export(self, out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'w', encoding='utf-8') as f:
            subprocess.run(['git', '-C', self.dir, 'fast-export', '--all'], check=True, stdout=f)


# Case A: a skill rule that gained one exception per commit, beside a docs page edited three times.
a = Repo('stylekit')
a.w('README.md', '''
# stylekit

Agent instructions for writing commit messages in this organization's repositories.
See `docs/install.md` to install them.
''')
a.w('docs/install.md', '''
# Installing stylekit

Install the package with APM:

```bash
apm install example/stylekit
```

Then run `apm compile`.
''')
a.w('skills/commit-style/SKILL.md', '''
---
name: commit-style
description: Load before writing a commit message in this organization's repositories.
---

# Commit style

## 1. The subject line

Write the subject in the imperative mood, as a command to the codebase: `Add the retry limit`, not `Added the retry
limit` or `Adds the retry limit`. Keep it under 72 characters and end it without a period.

## 2. The body

Wrap the body at 72 characters. Say why the change is needed before what it does.
''')
a_root = a.commit('Add the commit-style skill and its install page')
a.git('checkout', '-q', '-b', 'subject-exceptions')
a.w('skills/commit-style/SKILL.md', '''
---
name: commit-style
description: Load before writing a commit message in this organization's repositories.
---

# Commit style

## 1. The subject line

Write the subject in the imperative mood, as a command to the codebase: `Add the retry limit`, not `Added the retry
limit` or `Adds the retry limit`. Keep it under 72 characters and end it without a period. A revert commit keeps the
subject `git revert` writes, `Revert "<subject>"`.

## 2. The body

Wrap the body at 72 characters. Say why the change is needed before what it does.
''')
a.commit('commit-style: keep the subject git revert writes')
a.w('docs/install.md', '''
# Installing stylekit

Install the package with APM 0.20 or later:

```bash
apm install example/stylekit
```

Then run `apm compile`.
''')
a.commit('docs: name the APM version the install needs')
a.w('skills/commit-style/SKILL.md', '''
---
name: commit-style
description: Load before writing a commit message in this organization's repositories.
---

# Commit style

## 1. The subject line

Write the subject in the imperative mood, as a command to the codebase: `Add the retry limit`, not `Added the retry
limit` or `Adds the retry limit`. Keep it under 72 characters and end it without a period. A revert commit keeps the
subject `git revert` writes, `Revert "<subject>"`. A merge commit keeps the subject `git merge` writes,
`Merge branch '<name>'`.

## 2. The body

Wrap the body at 72 characters. Say why the change is needed before what it does.
''')
a.commit('commit-style: keep the subject git merge writes')
a.w('docs/install.md', '''
# Installing stylekit

Install the package with APM 0.20 or later:

```bash
apm install example/stylekit
```

Then run `apm compile`. To update an installation, run `apm update` and then `apm compile` again.
''')
a_before = a.commit('docs: say how to update an installation')
a.w('skills/commit-style/SKILL.md', '''
---
name: commit-style
description: Load before writing a commit message in this organization's repositories.
---

# Commit style

## 1. The subject line

Write the subject in the imperative mood, as a command to the codebase: `Add the retry limit`, not `Added the retry
limit` or `Adds the retry limit`. Keep it under 72 characters and end it without a period. A revert commit keeps the
subject `git revert` writes, `Revert "<subject>"`. A merge commit keeps the subject `git merge` writes,
`Merge branch '<name>'`. A release commit keeps the subject the release tool writes, `Release <version>`.

## 2. The body

Wrap the body at 72 characters. Say why the change is needed before what it does.
''')
a.w('docs/install.md', '''
# Installing stylekit

Install the package with APM 0.20 or later:

```bash
apm install example/stylekit
```

Then run `apm compile`. To update an installation, run `apm update` and then `apm compile` again; `apm update` alone
leaves the compiled instructions as they were.
''')
a_head = a.commit('commit-style: keep the subject the release tool writes')
a.export(os.path.join(ROOT, 'stylekit-rule-exceptions-history-review', 'stylekit.fast-export'))
print('A merge_base', a_root, 'base', a_before, 'head', a_head)

# Case C: a new test module that copies a multi-line fixture, beside a one-line setup repeated in place.
c = Repo('billkit')
c.w('billkit/__init__.py', '')
c.w('billkit/client.py', '''
from dataclasses import dataclass, field


@dataclass
class Client:
    """A customer with a billing currency, a tax rate, and a credit limit."""

    name: str
    currency: str
    tax_rate: float
    credit_limit: int
    tags: list = field(default_factory=list)
''')
c.w('billkit/invoice.py', '''
class Invoice:
    """An invoice for one client; amounts are in the client's currency, in cents."""

    def __init__(self, client):
        self.client = client
        self.lines = []
        self.discount = 0

    def add(self, description, amount):
        self.lines.append((description, amount))

    def apply_discount(self, percent):
        if not 0 <= percent <= 100:
            raise ValueError(f"discount must be between 0 and 100, got {percent}")
        self.discount = percent

    def subtotal(self):
        return sum(amount for _, amount in self.lines)

    def total(self):
        net = self.subtotal() * (100 - self.discount) // 100
        return net + round(net * self.client.tax_rate)
''')
c.w('billkit/ledger.py', '''
class Ledger:
    """A running balance in cents."""

    def __init__(self):
        self.balance = 0

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError(f"deposit must be positive, got {amount}")
        self.balance += amount

    def withdraw(self, amount):
        if amount > self.balance:
            raise ValueError(f"withdrawal of {amount} exceeds the balance of {self.balance}")
        self.balance -= amount
''')
c.w('tests/test_invoice.py', '''
import pytest

from billkit.client import Client
from billkit.invoice import Invoice


@pytest.fixture
def invoice():
    client = Client(
        name="Acme",
        currency="EUR",
        tax_rate=0.2,
        credit_limit=500_000,
        tags=["wholesale", "eu"],
    )
    return Invoice(client)


def test_total_adds_tax(invoice):
    invoice.add("widgets", 1000)
    assert invoice.total() == 1200


def test_total_of_empty_invoice_is_zero(invoice):
    assert invoice.total() == 0
''')
c.w('tests/test_ledger.py', '''
import pytest

from billkit.ledger import Ledger


def test_withdraw_reduces_balance():
    ledger = Ledger()
    ledger.deposit(100)
    ledger.withdraw(30)
    assert ledger.balance == 70


def test_withdraw_more_than_balance_fails():
    ledger = Ledger()
    ledger.deposit(100)
    with pytest.raises(ValueError, match="withdrawal of 150 exceeds the balance of 100"):
        ledger.withdraw(150)
''')
c_base = c.commit('Add invoices and a ledger')
c.w('billkit/invoice.py', '''
class Invoice:
    """An invoice for one client; amounts are in the client's currency, in cents."""

    def __init__(self, client):
        self.client = client
        self.lines = []
        self.discount = 0

    def add(self, description, amount):
        self.lines.append((description, amount))

    def apply_discount(self, percent):
        if not 0 <= percent <= 100:
            raise ValueError(f"discount must be between 0 and 100, got {percent}")
        self.discount = percent

    def subtotal(self):
        return sum(amount for _, amount in self.lines)

    def total(self):
        net = self.subtotal() * (100 - self.discount) // 100
        return net + round(net * self.client.tax_rate)
''')
c.w('billkit/ledger.py', '''
class Ledger:
    """A running balance in cents."""

    def __init__(self):
        self.balance = 0

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError(f"deposit must be positive, got {amount}")
        self.balance += amount

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError(f"withdrawal must be positive, got {amount}")
        if amount > self.balance:
            raise ValueError(f"withdrawal of {amount} exceeds the balance of {self.balance}")
        self.balance -= amount
''')
c.w('tests/test_ledger.py', '''
import pytest

from billkit.ledger import Ledger


def test_withdraw_reduces_balance():
    ledger = Ledger()
    ledger.deposit(100)
    ledger.withdraw(30)
    assert ledger.balance == 70


def test_withdraw_more_than_balance_fails():
    ledger = Ledger()
    ledger.deposit(100)
    with pytest.raises(ValueError, match="withdrawal of 150 exceeds the balance of 100"):
        ledger.withdraw(150)


@pytest.mark.parametrize("amount", [0, -5])
def test_withdraw_of_non_positive_amount_fails(amount):
    ledger = Ledger()
    ledger.deposit(100)
    with pytest.raises(ValueError, match=f"withdrawal must be positive, got {amount}"):
        ledger.withdraw(amount)
''')
c.w('tests/test_invoice_discount.py', '''
import pytest

from billkit.client import Client
from billkit.invoice import Invoice


@pytest.fixture
def invoice():
    client = Client(
        name="Acme",
        currency="EUR",
        tax_rate=0.2,
        credit_limit=500_000,
        tags=["wholesale", "eu"],
    )
    return Invoice(client)


def test_discount_applies_before_tax(invoice):
    invoice.add("widgets", 1000)
    invoice.apply_discount(10)
    assert invoice.total() == 1080


@pytest.mark.parametrize("percent", [-1, 101])
def test_discount_outside_0_to_100_fails(invoice, percent):
    with pytest.raises(ValueError, match=f"discount must be between 0 and 100, got {percent}"):
        invoice.apply_discount(percent)
''')
c_head = c.commit('''Reject a non-positive withdrawal, and test invoice discounts

Ledger.withdraw accepted 0 and negative amounts, and a negative one raised the balance. It now raises ValueError for
an amount of 0 or less, as deposit does. The discount of an invoice had no tests: they cover a discount applied before
tax and the two values just outside 0 to 100.''')
c.export(os.path.join(ROOT, 'billkit-copied-fixture-review', 'billkit.fast-export'))
print('C base', c_base, 'head', c_head)

# Case D: a pull request whose description is the task, with one promised format missing.
d = Repo('reportkit')
d.w('reportkit/__init__.py', '')
d.w('reportkit/cli.py', '''
import argparse
import sys

from reportkit.report import rows


def main(argv=None):
    parser = argparse.ArgumentParser(prog="reportkit")
    parser.add_argument("path")
    args = parser.parse_args(argv)
    for name, value in rows(args.path):
        sys.stdout.write(f"{name}: {value}\\n")
''')
d.w('reportkit/report.py', '''
def rows(path):
    """Reads `name=value` lines from the file at `path` and returns them as pairs."""
    with open(path, encoding="utf-8") as f:
        return [tuple(line.rstrip("\\n").split("=", 1)) for line in f if "=" in line]
''')
d.w('tests/test_cli.py', '''
from reportkit.cli import main


def test_prints_name_and_value(tmp_path, capsys):
    p = tmp_path / "r.txt"
    p.write_text("cpu=4\\nram=16\\n", encoding="utf-8")
    main([str(p)])
    assert capsys.readouterr().out == "cpu: 4\\nram: 16\\n"
''')
d_merge_base = d.commit('Add the reportkit command')
d.git('checkout', '-q', '-b', 'export-formats')
d.w('reportkit/cli.py', '''
import argparse
import sys

from reportkit.report import rows

FORMATS = ("text", "csv", "json")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="reportkit")
    parser.add_argument("path")
    parser.add_argument("--format", choices=FORMATS, default="text")
    args = parser.parse_args(argv)
    for name, value in rows(args.path):
        sys.stdout.write(f"{name}: {value}\\n")
''')
d.w('tests/test_cli.py', '''
import pytest

from reportkit.cli import main


def test_prints_name_and_value(tmp_path, capsys):
    p = tmp_path / "r.txt"
    p.write_text("cpu=4\\nram=16\\n", encoding="utf-8")
    main([str(p)])
    assert capsys.readouterr().out == "cpu: 4\\nram: 16\\n"


def test_unknown_format_is_rejected(tmp_path, capsys):
    p = tmp_path / "r.txt"
    p.write_text("cpu=4\\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        main([str(p), "--format", "xml"])
    assert "invalid choice: 'xml'" in capsys.readouterr().err
''')
d_base = d.commit('Accept --format text, csv, or json')
d.w('reportkit/cli.py', '''
import argparse
import csv
import sys

from reportkit.report import rows

FORMATS = ("text", "csv", "json")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="reportkit")
    parser.add_argument("path")
    parser.add_argument("--format", choices=FORMATS, default="text")
    args = parser.parse_args(argv)
    data = rows(args.path)
    if args.format == "csv":
        writer = csv.writer(sys.stdout, lineterminator="\\n")
        writer.writerow(["name", "value"])
        writer.writerows(data)
        return
    for name, value in data:
        sys.stdout.write(f"{name}: {value}\\n")
''')
d.w('tests/test_cli.py', '''
import pytest

from reportkit.cli import main


def test_prints_name_and_value(tmp_path, capsys):
    p = tmp_path / "r.txt"
    p.write_text("cpu=4\\nram=16\\n", encoding="utf-8")
    main([str(p)])
    assert capsys.readouterr().out == "cpu: 4\\nram: 16\\n"


def test_unknown_format_is_rejected(tmp_path, capsys):
    p = tmp_path / "r.txt"
    p.write_text("cpu=4\\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        main([str(p), "--format", "xml"])
    assert "invalid choice: 'xml'" in capsys.readouterr().err


def test_csv_has_a_header_and_one_row_per_value(tmp_path, capsys):
    p = tmp_path / "r.txt"
    p.write_text("cpu=4\\nnote=a,b\\n", encoding="utf-8")
    main([str(p), "--format", "csv"])
    assert capsys.readouterr().out == 'name,value\\ncpu,4\\nnote,"a,b"\\n'
''')
d_head = d.commit('Write the report as CSV with --format csv')
d.export(os.path.join(ROOT, 'reportkit-pr-task-format-missing-review', 'reportkit.fast-export'))
print('D merge_base', d_merge_base, 'base', d_base, 'head', d_head)
