# Usage: source scripts/env_local.bash
# Local simulation only. Real robots need their actual network settings.
_tasknuaa_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ ! -f "$_tasknuaa_root/devel/setup.bash" ]]; then
  echo "Workspace not built; run catkin_make in $_tasknuaa_root" >&2
  unset _tasknuaa_root
  return 1
fi
source "$_tasknuaa_root/devel/setup.bash"
export ROS_MASTER_URI=http://localhost:11311
unset ROS_IP ROS_HOSTNAME
export TURTLEBOT3_MODEL=burger
unset _tasknuaa_root
