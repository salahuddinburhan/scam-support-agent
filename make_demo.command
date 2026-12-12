#!/bin/bash
# Build the local practice demonstration using recording-only tools in scratch.
set -euo pipefail
umask 077
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
export CAPSTONE4_ROOT="${CAPSTONE4_ROOT:-$here}"
recording="$here/scripts/demo_recording"
if [[ ! -f "$CAPSTONE4_ROOT/agent_skeleton/agent.py" || ! -f "$recording/record.cjs" ]]; then
  printf '%s\n' "Set CAPSTONE4_ROOT to the Capstone 4 project and keep the recording scripts next to this launcher." >&2
  exit 1
fi
if [[ "$(uname -s)" != Darwin ]]; then
  printf '%s\n' "This recording launcher uses Google Chrome and Node.js on macOS." >&2
  exit 1
fi
output="${1:-$HOME/Movies/SelamatPay Demo}"
export DEMO_PYTHON="${DEMO_PYTHON:-$CAPSTONE4_ROOT/.venv/bin/python}"
if [[ ! -x "$DEMO_PYTHON" ]]; then
  printf '%s\n' "Set DEMO_PYTHON to your Capstone Python 3.10+ executable." >&2
  exit 1
fi
export DEMO_SCRATCH="$(mktemp -d "${TMPDIR:-/tmp}/selamatpay-demo.XXXXXX")"
trap 'rm -rf -- "$DEMO_SCRATCH"' EXIT
if [[ -z "${DEMO_TOOLS_DIR:-}" ]]; then
  export DEMO_TOOLS_DIR="$DEMO_SCRATCH/tools"
  npm install --prefix "$DEMO_TOOLS_DIR" --no-audit --no-fund \
    playwright@1.66.0 @ffmpeg-installer/ffmpeg@1.1.0 @ffprobe-installer/ffprobe@2.1.2
fi
if [[ -z "${DEMO_FFMPEG:-}" ]]; then
  DEMO_FFMPEG="$(command -v ffmpeg || node -p 'require(process.env.DEMO_TOOLS_DIR + "/node_modules/@ffmpeg-installer/ffmpeg").path')"
fi
if [[ -z "${DEMO_FFPROBE:-}" ]]; then
  DEMO_FFPROBE="$(command -v ffprobe || node -p 'require(process.env.DEMO_TOOLS_DIR + "/node_modules/@ffprobe-installer/ffprobe").path')"
fi
export DEMO_FFMPEG DEMO_FFPROBE
node "$recording/record.cjs" > >(tee "$DEMO_SCRATCH/smoke.json")
"$DEMO_PYTHON" "$recording/render.py" "$output"
printf 'Demo ready in: %s\n' "$output"
