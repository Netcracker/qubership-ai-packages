#!/usr/bin/env bash
set -euo pipefail
# shellcheck source=/dev/null
. "/home/t3/.config/vite-plus/env"

ISO_BASE="/home/t3/tmp/neon-skill-hypotheses/iso"
mkdir -p "$ISO_BASE"
echo 1000 > /proc/self/oom_score_adj
AVAIL_MB=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)
if [ "$AVAIL_MB" -lt 10000 ]; then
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
if [ -d /home/t3/.local/share/vite-plus ]; then
  ln -s /home/t3/.local/share/vite-plus "$ISO_DIR/xdg_data/vite-plus"
elif [ -d /home/t3/tmp/test-authoring-exp/vp_data/vite-plus ]; then
  ln -s /home/t3/tmp/test-authoring-exp/vp_data/vite-plus "$ISO_DIR/xdg_data/vite-plus"
fi
if [ -d /home/t3/.cache/vite-plus ]; then
  ln -s /home/t3/.cache/vite-plus "$ISO_DIR/xdg_cache/vite-plus"
elif [ -d /home/t3/tmp/test-authoring-exp/vp_cache/vite-plus ]; then
  ln -s /home/t3/tmp/test-authoring-exp/vp_cache/vite-plus "$ISO_DIR/xdg_cache/vite-plus"
fi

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
  ELECTRON_CACHE="/home/t3/.cache/electron" \
  PNPM_STORE_DIR="/home/t3/.local/share/pnpm/store/v11" \
  npm_config_store_dir="/home/t3/.local/share/pnpm/store/v11" \
  VITEST_MAX_WORKERS="$WORKERS" \
  CI=1 \
  "${ARGS[@]}"
