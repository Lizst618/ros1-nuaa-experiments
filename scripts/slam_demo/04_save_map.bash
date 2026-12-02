#!/usr/bin/env bash
TASKNUAA_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$TASKNUAA_ROOT" || exit 1
mkdir -p results/slam results/rosbag bagfiles maps
source scripts/env_local.bash
set -o pipefail
printf "\033]0;%s@%s: %s\007" "$USER" "$(hostname)" "$PWD"
set -x
rosrun map_server map_saver -f "$TASKNUAA_ROOT/maps/my_map" 2>&1 | tee results/slam/map_save.log
set +x
exec bash
