#!/usr/bin/env bash
TASKNUAA_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$TASKNUAA_ROOT" || exit 1
mkdir -p results/slam results/rosbag bagfiles maps
source scripts/env_local.bash
printf '\033]0;%s@%s: ~/taskNUAA\007' "$USER" "$(hostname)"
set -x
roslaunch --disable-title turtlebot3_navigation move_base.launch
set +x
exec bash
