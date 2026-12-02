#!/usr/bin/env bash
set -euo pipefail
# Requires Ubuntu 20.04 with the ROS Noetic apt repository already configured.
sudo apt-get update
sudo apt-get install -y \
  build-essential cmake git python3-rosdep python3-rosinstall \
  python3-rosinstall-generator python3-wstool python3-catkin-pkg python3-empy \
  graphviz net-tools gnome-terminal \
  ros-noetic-desktop-full ros-noetic-turtle-tf \
  ros-noetic-rqt-console ros-noetic-rqt-graph ros-noetic-rqt-plot \
  ros-noetic-rqt-tf-tree ros-noetic-interactive-marker-tutorials \
  ros-noetic-turtlebot3 ros-noetic-turtlebot3-msgs \
  ros-noetic-turtlebot3-gazebo ros-noetic-dynamixel-sdk \
  ros-noetic-gmapping ros-noetic-navigation ros-noetic-map-server
