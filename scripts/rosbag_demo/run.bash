#!/usr/bin/env bash
TASKNUAA_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$TASKNUAA_ROOT" || exit 1
mkdir -p results/slam results/rosbag bagfiles maps
source scripts/env_local.bash
printf '\033]0;%s@%s: ~/taskNUAA\007' "$USER" "$(hostname)"
set -o pipefail
set -x
python3 -u scripts/rosbag_demo/record_replay.py 2>&1 | tee results/rosbag/record_replay.log
set +x
exec bash
