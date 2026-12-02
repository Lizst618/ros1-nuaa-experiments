#!/usr/bin/env bash
set -eo pipefail
TASKNUAA_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ ! -f /opt/ros/noetic/setup.bash ]]; then
  echo 'ROS Noetic is required. See README.md.' >&2
  exit 1
fi
source /opt/ros/noetic/setup.bash
cd "$TASKNUAA_ROOT"
if [[ ! -e src/CMakeLists.txt ]]; then
  catkin_init_workspace src
fi
catkin_make -j2 -l2 -DPYTHON_EXECUTABLE=/usr/bin/python3
mkdir -p maps bagfiles results/slam results/rosbag
