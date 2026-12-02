# SLAM 建图与路径规划记录

## 实际执行情况

采用已安装的 ROS Noetic TurtleBot3 开源功能包：Gazebo、Gmapping、map_server、AMCL、move_base。模型为 burger，场景为 TurtleBot3 World。

用户此前手动探索后，虚拟机重启，尚未保存的地图未保留下来。本次重新启动仿真，使用 Gmapping 配合 move_base 依次访问九个采集点，逐段保存地图。该地图是重启后重新采集生成的，不能作为前一次手动探索地图的恢复件。

## 运行命令

各步骤在独立终端运行，终端保留默认 lzc 用户标题。`--disable-title` 防止 roslaunch 改写终端标题。

```bash
source ~/taskNUAA/scripts/env_local.bash
roslaunch --disable-title turtlebot3_gazebo turtlebot3_world.launch
```

```bash
roslaunch --disable-title turtlebot3_slam turtlebot3_slam.launch slam_methods:=gmapping
```

```bash
rosrun map_server map_saver -f ~/taskNUAA/maps/my_map
```

停止建图节点及键盘控制后，启动导航：

```bash
roslaunch --disable-title turtlebot3_navigation turtlebot3_navigation.launch map_file:=~/taskNUAA/maps/my_map.yaml
```

本次由 `scripts/slam_demo/navigation_test.py` 发布建图结束时记录的初始位姿，并发送导航目标。手工操作时，可以在 RViz 中使用 `2D Pose Estimate` 初始化位姿，使用 `2D Nav Goal` 指定目标。

## 验证结果

- 地图文件：`maps/my_map.yaml`、`maps/my_map.pgm`。
- 自动重建采集过程：`results/slam/recovered_mapping.log`。
- 导航目标：map 坐标系 `(1.50, 0.55)` 米。
- move_base 返回状态：3，SUCCEEDED。
- 最终位置：约 `(1.474, 0.525)` 米。
- 位置误差：约 0.0365 米。
- 观察到的最长全局规划路径：145 个位姿点。
- 验证包含实际仿真行驶，不只是启动节点或检查服务。
- 单条成功路径不代表任意目标均可到达；灰色未知区域和障碍物不宜作为目标。

## 截图

本地截图：`../results/slam/gmapping.png`（运行产物，不随 Git 分发）。

本地截图：`../results/slam/saved_map.png`（运行产物，不随 Git 分发）。

本地截图：`../results/slam/navigation.png`（运行产物，不随 Git 分发）。

原始导航结果见 `results/slam/navigation_result.json`，终端输出见 `results/slam/navigation_test.log`。
