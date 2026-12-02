#!/usr/bin/env bash
TASKNUAA_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$TASKNUAA_ROOT" || exit 1
mkdir -p results/slam results/rosbag bagfiles maps
source scripts/env_local.bash
set -o pipefail
printf "\033]0;%s@%s: %s\007" "$USER" "$(hostname)" "$PWD"
set -x
python3 scripts/slam_demo/map_patrol.py 2>&1 | tee results/slam/mapping_patrol.log
set +x
exec bash
