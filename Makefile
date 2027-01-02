# Local equivalents of the CI checks in .github/workflows/.
# `apm`, `doccmd`, and the Python under scripts/ and tests/ all run through uv.
# `make test` also needs Node 22 or later on PATH for the node:test suites (Node 24 or later for the allowance suite,
# which uses node:sqlite); `make test-node` runs the suites of the other scripts alone.
#
#   make check               # the marketplace gate (.github/workflows/marketplace.yml, validate job)
#   make check-descriptions  # verify all skill description fields are <= 1020 chars
#   make verify-docs         # run the consumer guide's commands (verify-docs job)
#   make pack                # regenerate .claude-plugin/marketplace.json
#
# verify-docs runs the documented consumer flow against a *published* revision,
# so DOC_REF must be reachable on DOC_REPO. Both default to the current commit
# on `origin`, so push first, or override:
#   make verify-docs DOC_REF=v1.1.0
#   make verify-docs DOC_REPO=Netcracker/qubership-ai-packages DOC_REF=main

APM    := uvx --python 3.15 --from apm-cli --with-requirements $(CURDIR)/requirements.txt apm
DOCCMD := uvx --python 3.15 --from doccmd --with-requirements $(CURDIR)/requirements.txt doccmd
# scripts/check-skill-descriptions.py imports PyYAML, pinned in requirements.txt.
PYTHON := uv run --python 3.15 --with-requirements $(CURDIR)/requirements.txt --no-project python

DOC_REPO ?= $(shell git remote get-url origin | sed -E -e 's|^.*github\.com[:/]||' -e 's|\.git$$||')
DOC_REF  ?= $(shell git rev-parse HEAD)
MODE     ?= all
TARGETS  ?= claude,codex,cursor

.PHONY: help install pack check check-descriptions verify-docs test test-node install-smoke

help:
	@echo "install             Install the locked apm.yml dependencies into apm_modules/ (pack needs them)"
	@echo "pack                Regenerate .claude-plugin/marketplace.json"
	@echo "check               Validate the index: versions aligned + in sync (no writes)"
	@echo "check-descriptions  Verify all skill descriptions are <= 1020 chars"
	@echo "verify-docs         Run the consumer guide commands (DOC_REPO=$(DOC_REPO) DOC_REF=<ref>, must be pushed)"
	@echo "test                Network-free producer/consumer round-trip (tests/marketplace_roundtrip.sh), then test-node"
	@echo "test-node           The node:test suites of the scripts skills ship (Node 22 or later; allowance needs Node 24 and runs from test)"
	@echo "install-smoke       Install each package into a fresh project (MODE=all|diff, needs network)"

install:
	$(APM) install --frozen --only apm

pack: install
	$(APM) pack

check: install
	$(APM) pack --check-versions --check-clean --dry-run

check-descriptions:
	$(PYTHON) scripts/check-skill-descriptions.py

verify-docs:
	@tmp=$$(mktemp -d) && mkdir -p "$$tmp/.claude" && cd "$$tmp" && \
	DOC_REPO='$(DOC_REPO)' DOC_REF='$(DOC_REF)' APM_REQUIREMENTS='$(CURDIR)/requirements.txt' \
	$(DOCCMD) --language=bash --group-marker=verify \
		--command='$(CURDIR)/scripts/verify-doc-block.sh' \
		'$(CURDIR)/docs/consuming-packages.md'

test:
	node --test tests/allowance/*.test.mjs
	$(PYTHON) -m unittest discover -s tests/renovate-policy -p 'test_*.py'
	$(PYTHON) -m unittest discover -s tests/troubleshooting-skill-creator -p 'test_*.py'
	$(PYTHON) -m unittest discover -s tests/check-skill-descriptions -p 'test_*.py'
	$(PYTHON) -m unittest discover -s tests/final-review -p 'test_*.py'
	$(PYTHON) -m unittest discover -s tests/review-delivery -p 'test_*.py'
	$(PYTHON) -m unittest discover -s tests/adversarial-code-review -p 'test_*.py'
	$(PYTHON) -m unittest discover -s tests/eval-candidates -p 'test_*.py'
	$(PYTHON) -m unittest discover -s tests/run-skill-case -p 'test_*.py'
	$(PYTHON) -m unittest discover -s tests/cross-review -p 'test_*.py'
	$(PYTHON) -m unittest discover -s tests/install-smoke -p 'test_*.py'
	bash agent-packages/test-authoring/scripts/check-skill.sh agent-packages/test-authoring
	bash agent-packages/test-authoring/scripts/check-skill.sh agent-packages/final-review
	bash agent-packages/test-authoring/scripts/check-skill.sh agent-packages/blackbox-test-design
	$(PYTHON) -m unittest discover -s tests/blackbox-test-design -p 'test_*.py'
	$(PYTHON) -m unittest discover -s tests/change-description-authoring-cases -p 'test_*.py'
	bash agent-packages/test-authoring/scripts/check-skill.sh agent-packages/telemetry-authoring
	$(MAKE) test-node
	bash tests/marketplace_roundtrip.sh
	python3 -m unittest discover -s agent-packages/pr-qa-review/tests -v

# The node:test suites of the scripts skills ship, except the allowance suite, which needs Node 24 and runs from `test`.
# CI also runs them on the oldest Node the skills name.
test-node:
	node --test tests/helmchart-authoring/check-chart.test.mjs

# Install each marketplace package into a fresh project (claude,codex,cursor).
# MODE=all installs everything; MODE=diff BASE_SHA=<sha> installs only changed packages,
# or everything when the diff touches requirements.txt or the smoke's own files.
install-smoke:
	@APM_REQUIREMENTS='$(CURDIR)/requirements.txt' MODE='$(MODE)' TARGETS='$(TARGETS)' BASE_SHA='$(BASE_SHA)' \
		bash '$(CURDIR)/scripts/install-smoke.sh'
