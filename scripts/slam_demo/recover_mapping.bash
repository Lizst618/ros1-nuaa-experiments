#!/usr/bin/env bash
TASKNUAA_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$TASKNUAA_ROOT" || exit 1
mkdir -p results/slam results/rosbag bagfiles maps
source scripts/env_local.bash
printf '\033]0;%s@%s: ~/taskNUAA\007' "$USER" "$(hostname)"
set -o pipefail
set -x
python3 scripts/slam_demo/recover_mapping.py 2>&1 | tee results/slam/recovered_mapping.log
set +x
exec bash
