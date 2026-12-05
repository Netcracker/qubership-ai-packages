# Local equivalents of the CI checks in .github/workflows/.
# `apm`, `doccmd`, and the Python under scripts/ and tests/ all run through uv,
# so nothing needs a global install.
#
#   make check               # the marketplace gate (marketplace.yml, validate job) and check-case-results
#   make check-descriptions  # verify all skill description fields are <= 1020 chars
#   make check-case-results  # committed skill-case results follow the effort-directory rules (case-results.yml)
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
# check-case-results applies its Target-pair rule only to result directories added since this revision.
CASE_RESULTS_BASE ?= $(shell git merge-base HEAD origin/main 2>/dev/null)

.PHONY: help pack check check-descriptions check-case-results verify-docs test install-smoke

help:
	@echo "pack                Regenerate .claude-plugin/marketplace.json"
	@echo "check               Validate the index: versions aligned + in sync (no writes)"
	@echo "check-descriptions  Verify all skill descriptions are <= 1020 chars"
	@echo "check-case-results  Verify committed skill-case results: no legacy <model>/ beside <model>-<effort>/"
	@echo "verify-docs         Run the consumer guide commands (DOC_REPO=$(DOC_REPO) DOC_REF=<ref>, must be pushed)"
	@echo "test                Network-free producer/consumer round-trip (tests/marketplace_roundtrip.sh)"
	@echo "install-smoke       Install each package into a fresh project (MODE=all|diff, needs network)"

pack:
	$(APM) pack

check: check-case-results
	$(APM) pack --check-versions --check-clean --dry-run

check-descriptions:
	$(PYTHON) scripts/check-skill-descriptions.py

check-case-results:
	$(PYTHON) scripts/check_case_results.py $(if $(CASE_RESULTS_BASE),--base $(CASE_RESULTS_BASE))

verify-docs:
	@tmp=$$(mktemp -d) && mkdir -p "$$tmp/.claude" && cd "$$tmp" && \
	DOC_REPO='$(DOC_REPO)' DOC_REF='$(DOC_REF)' APM_REQUIREMENTS='$(CURDIR)/requirements.txt' \
	$(DOCCMD) --language=bash --group-marker=verify \
		--command='$(CURDIR)/scripts/verify-doc-block.sh' \
		'$(CURDIR)/docs/consuming-packages.md'

test:
	$(PYTHON) -m unittest discover -s tests/renovate-policy -p 'test_*.py'
	$(PYTHON) -m unittest discover -s tests/troubleshooting-skill-creator -p 'test_*.py'
	$(PYTHON) -m unittest discover -s tests/check-skill-descriptions -p 'test_*.py'
	$(PYTHON) -m unittest discover -s tests/final-review -p 'test_*.py'
	$(PYTHON) -m unittest discover -s tests/eval-candidates -p 'test_*.py'
	$(PYTHON) -m unittest discover -s tests/run-skill-case -p 'test_*.py'
	$(PYTHON) -m unittest discover -s tests/check-case-results -p 'test_*.py'
	bash agent-packages/test-authoring/scripts/check-skill.sh agent-packages/test-authoring
	bash agent-packages/test-authoring/scripts/check-skill.sh agent-packages/final-review
	bash agent-packages/test-authoring/scripts/check-skill.sh agent-packages/blackbox-test-design
	$(PYTHON) -m unittest discover -s tests/blackbox-test-design -p 'test_*.py'
	bash agent-packages/test-authoring/scripts/check-skill.sh agent-packages/telemetry-authoring
	bash tests/marketplace_roundtrip.sh

# Install each marketplace package into a fresh project (claude,codex,cursor).
# MODE=all installs everything; MODE=diff BASE_SHA=<sha> installs only changed packages.
install-smoke:
	@APM_REQUIREMENTS='$(CURDIR)/requirements.txt' MODE='$(MODE)' TARGETS='$(TARGETS)' BASE_SHA='$(BASE_SHA)' \
		bash '$(CURDIR)/scripts/install-smoke.sh'
