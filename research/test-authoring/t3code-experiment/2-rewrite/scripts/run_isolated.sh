#!/usr/bin/env bash
set -euo pipefail
# Safe isolated runner for T3 Code tests, installs, and browser runs.
# - Points HOME and T3 state vars to an on-disk temporary directory under /home/t3/tmp/t3code-tests-research
# - Strips GitHub credentials and live server port/service vars
# - Reuses on-disk vite-plus runtime under $RES/vp_data (no Node redownloads, no writes to real HOME)
# - Sets oom_score_adj=1000 and refuses to start (exit 75) if MemAvailable < 12000 MB
# - Allows up to 8 workers when MemAvailable >= 16384 MB, otherwise caps at 4
# shellcheck source=/dev/null
. "/home/t3/.config/vite-plus/env"

RES="/home/t3/tmp/test-authoring-exp"
ISO_BASE="/home/t3/tmp/test-authoring-exp/iso"
mkdir -p "$ISO_BASE"
echo 1000 > /proc/self/oom_score_adj
AVAIL_MB=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)
if [ "$AVAIL_MB" -lt 12000 ]; then
  echo "run_isolated: only ${AVAIL_MB} MB available, refusing to start" >&2
  exit 75
fi

MAX_ALLOWED=4
if [ "$AVAIL_MB" -ge 16384 ]; then
  MAX_ALLOWED=8
fi
WORKERS="${VITEST_MAX_WORKERS:-$MAX_ALLOWED}"
if [ "$WORKERS" -gt "$MAX_ALLOWED" ]; then
  WORKERS="$MAX_ALLOWED"
fi

ISO_DIR="$(mktemp -d "$ISO_BASE/iso-XXXXXX")"
trap 'rm -rf "$ISO_DIR"' EXIT
mkdir -p "$ISO_DIR/home/.cache" "$ISO_DIR/t3home" "$ISO_DIR/tmp" "$ISO_DIR/xdg_config" "$ISO_DIR/xdg_data" "$ISO_DIR/xdg_cache"

if [ -d /home/t3/.cache/electron ]; then
  ln -s /home/t3/.cache/electron "$ISO_DIR/home/.cache/electron"
fi
if [ -d "$RES/vp_data/vite-plus" ]; then
  ln -s "$RES/vp_data/vite-plus" "$ISO_DIR/xdg_data/vite-plus"
fi
if [ -d "$RES/vp_cache/vite-plus" ]; then
  ln -s "$RES/vp_cache/vite-plus" "$ISO_DIR/xdg_cache/vite-plus"
fi

# Adjust --maxWorkers=N argument if caller requested more than MAX_ALLOWED
ARGS=()
for arg in "$@"; do
  if [[ "$arg" == --maxWorkers=* ]]; then
    req="${arg#--maxWorkers=}"
    if [[ "$req" =~ ^[0-9]+$ ]] && [ "$req" -gt "$MAX_ALLOWED" ]; then
      ARGS+=("--maxWorkers=$MAX_ALLOWED")
    else
      ARGS+=("$arg")
    fi
  else
    ARGS+=("$arg")
  fi
done

# No exec: keeps EXIT trap active so ISO_DIR is always removed.
env \
  -u GITHUB_TOKEN \
  -u GH_TOKEN \
  -u GITHUB_API_TOKEN \
  -u T3CODE_PORT \
  -u T3CODE_HOST \
  -u T3CODE_DEV_AUTH_TOKEN \
  -u T3_BOOT_SERVICE_UNIT \
  -u T3CODE_DEV_INSTANCE \
  -u T3CODE_PORT_OFFSET \
  HOME="$ISO_DIR/home" \
  T3CODE_HOME="$ISO_DIR/t3home" \
  XDG_CONFIG_HOME="$ISO_DIR/xdg_config" \
  XDG_DATA_HOME="$ISO_DIR/xdg_data" \
  XDG_CACHE_HOME="$ISO_DIR/xdg_cache" \
  TMPDIR="$ISO_DIR/tmp" \
  PLAYWRIGHT_BROWSERS_PATH="/home/t3/tmp/test-authoring-exp/pw_browsers" \
  ELECTRON_CACHE="/home/t3/.cache/electron" \
  PNPM_STORE_DIR="/home/t3/.local/share/pnpm/store/v11" \
  npm_config_store_dir="/home/t3/.local/share/pnpm/store/v11" \
  VITEST_MAX_WORKERS="$WORKERS" \
  CI=1 \
  "${ARGS[@]}"
