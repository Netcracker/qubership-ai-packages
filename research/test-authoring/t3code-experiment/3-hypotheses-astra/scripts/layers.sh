#!/usr/bin/env bash
set -eu
cd /home/t3/research/2026-12-28-test-authoring-rewrite/arm_r/outputs
for d in M07_neon M09_opus M15_neon M19_neon M43_opus M53_neon M58_neon; do
    grep -nHE '^\+.*Layer\.(mock|succeed)\(' "$d/rewrite.patch"
done
