#!/usr/bin/env bash
# One fresh agent run: run_one.sh <model> <run-name>
# The agent sees an empty home, the affected xarray environment (read-only) and
# an empty /work. This project, its notes and other sessions are not mounted.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
model=$1; out="$root/blind/runs/$2"
mkdir -p "$out/work"
cfg=${CLAUDE_CONFIG_DIR:-$HOME/.claude}
py=$(dirname "$(dirname "$(dirname "$(readlink -f "$root/.venvs/xarray-buggy/bin/python")")")")
resolv=$(readlink -f /etc/resolv.conf)
args=(--ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib /lib64
  --dir /etc --ro-bind /etc/ssl /etc/ssl --ro-bind /etc/ca-certificates /etc/ca-certificates
  --ro-bind /etc/passwd /etc/passwd --ro-bind /etc/nsswitch.conf /etc/nsswitch.conf
  --ro-bind "$resolv" /etc/resolv.conf --dev /dev --proc /proc --tmpfs /tmp --dir /home/agent
  --ro-bind "$py" "$py" --dir /cfg --ro-bind "$cfg/.credentials.json" /cfg/.credentials.json)
exec timeout "${BLIND_TIMEOUT:-900}" bwrap "${args[@]}" \
  --bind "$out/work" /work --ro-bind "$root/.venvs/xarray-buggy" /venv \
  --unshare-pid --die-with-parent --chdir /work --clearenv \
  --setenv PATH /usr/bin:/bin --setenv HOME /home/agent --setenv LANG C.UTF-8 \
  --setenv CLAUDE_CONFIG_DIR /cfg --setenv PYTHONDONTWRITEBYTECODE 1 \
  /usr/bin/claude -p "$(cat "$root/blind/prompt.txt")" --model "$model" \
  --safe-mode --strict-mcp-config --tools Read,Write,Edit,Bash \
  --dangerously-skip-permissions --max-budget-usd 4 \
  --output-format stream-json --verbose >"$out/transcript.jsonl" 2>"$out/stderr.log" </dev/null
