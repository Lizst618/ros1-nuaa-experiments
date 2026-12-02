# ROS1 综合实验：基础编程、工具、建图与导航

南航《机器人操作系统创新应用综合实验》前两个实验的 catkin 工作空间。包含 C++ 发布/订阅与服务、自定义消息、TF 小乌龟跟随、rqt、RViz 交互标记、Gazebo、TurtleBot3 SLAM/导航和 rosbag 操作。

**适用环境：Ubuntu 20.04 + ROS1 Noetic + Python 3 + Gazebo 11。** 本仓库使用 ROS1，不能直接在 ROS2 工作空间编译。通信代码为本地编写的教学实现；TurtleBot3、TF 示例等来自系统安装的开源 ROS 包。

## 1. 克隆、安装、编译

在 GitHub 页面点击 **Code → HTTPS**，复制本仓库地址：

```bash
# 将 <仓库HTTPS地址> 替换为 Code 按钮中复制的地址
 git clone <仓库HTTPS地址> ~/taskNUAA
cd ~/taskNUAA
```

先安装 ROS Noetic 并配置其 apt 软件源，再执行：

```bash
bash scripts/install_dependencies.bash
bash scripts/build_workspace.bash
source scripts/env_local.bash
```

第一次使用 rosdep 时执行（已初始化的电脑跳过 init）：

```bash
sudo rosdep init
rosdep update
rosdep install --from-paths src --ignore-src -r -y
```

**之后每开一个实验终端，均先执行：**

```bash
cd ~/taskNUAA
source scripts/env_local.bash
```

这个脚本加载当前工作空间，使用 `http://localhost:11311`，清除旧的 `ROS_IP/ROS_HOSTNAME`，设置 `TURTLEBOT3_MODEL=burger`。克隆到其他位置也可以，进入实际目录即可。不会自动修改 `.bashrc`。

除非另有说明，整个实验只运行一个 Master。在独立终端启动并保持：

```bash
roscore
```

如果使用 roslaunch 且本机没有 Master，它会自动启动 Master；此时不要重复运行 roscore。结束节点使用 `Ctrl+C`。切换不同小乌龟实验前应关闭上一组节点，避免重复节点名和多个速度发布者。

## 2. 实验一：ROS 基础编程

### 1.1 安装验证与 Linux 基础

```bash
rosversion -d                 # noetic
rospack find roscpp
```

在临时练习目录体验文件操作：

```bash
mkdir -p /tmp/tasknuaa_shell_practice
cd /tmp/tasknuaa_shell_practice
pwd
touch a.txt
cp a.txt b.txt
mv b.txt c.txt
ls -l
rm c.txt
```

终端 A 启动小乌龟，终端 B 控制方向：

```bash
# A
rosrun turtlesim turtlesim_node
```

```bash
# B：点击该终端后使用方向键 ↑ ↓ ← →
rosrun turtlesim turtle_teleop_key
```

### 1.2 功能包、元功能包与清单

```bash
rospack find turtlesim
ls "$(rospack find turtlesim)"
cat "$(rospack find turtlesim)/package.xml"
cat "$(rospack find ros_tutorials)/package.xml"
```

`package.xml` 声明名称、版本、维护者和依赖；源代码包的 `CMakeLists.txt` 定义构建规则。apt 安装的包目录不一定包含源码及原始构建文件。`ros_tutorials` 是元功能包，其 `<export>` 中包含 `<metapackage/>`，用于组织一组功能包。

### 1.3 工作空间和通信包

`src/` 存放源码；编译后生成 `build/` 和 `devel/`，这些生成目录不提交 Git。

仓库已提供 `learning_communication`，**不要再次创建同名包**。若从零练习，可在另一个空工作空间执行：

```bash
mkdir -p ~/practice_ws/src
cd ~/practice_ws/src
source /opt/ros/noetic/setup.bash
catkin_init_workspace
catkin_create_pkg learning_communication std_msgs rospy roscpp
cd ..
catkin_make
source devel/setup.bash
```

回到本仓库后，使用 `source scripts/env_local.bash` 恢复本课程环境。

### 1.4 工作空间覆盖

仓库中的 `src/roscpp_tutorials` 是指导书允许的**最小同名练习包**，不包含系统 roscpp_tutorials 的完整示例。它专门用于验证路径优先级。

```bash
source /opt/ros/noetic/setup.bash
rospack find roscpp_tutorials
# /opt/ros/noetic/share/roscpp_tutorials

cd ~/taskNUAA
source devel/setup.bash
rospack find roscpp_tutorials
# 当前克隆目录/src/roscpp_tutorials
```

如需系统包中的示例，在新终端只加载 `/opt/ros/noetic/setup.bash`。

### 1.5 Publisher / Subscriber 与自定义消息

终端 A：

```bash
rosrun learning_communication talker
```

终端 B：

```bash
rosrun learning_communication listener
```

预期分别持续输出 `Hello World N` 与 `Received: Hello World N`。也可用下面命令同时启动两者（不要与上面重复启动）：

```bash
roslaunch --disable-title learning_communication topic_demo.launch
```

检查话题及自定义消息：

```bash
rostopic list
rostopic info /chatter
rostopic echo -n 1 /chatter
rosmsg show learning_communication/Person
rqt_graph
```

`talker.cpp` 用 `advertise` 发布，`listener.cpp` 用 `subscribe` 接收。`msg/Person.msg` 定义姓名、年龄、性别；CMake 中使用 `add_message_files` 和 `generate_messages`。本例 chatter 使用 `std_msgs/String`，Person 用于消息定义与生成练习。

### 1.6 Service / Client

在小乌龟仿真器运行时执行：

```bash
rosservice list
rosservice call /clear
rosservice type /spawn | rossrv show
rosservice call /spawn "x: 8.0
y: 8.0
theta: 0.0
name: 'turtle2'"
```

预期返回 `name: "turtle2"`，窗口出现第二只乌龟；如果已存在同名乌龟，先调用 `/reset` 或重新启动仿真。

自定义加法服务，终端 A：

```bash
rosrun learning_communication server
```

终端 B：

```bash
rossrv show learning_communication/AddTwoInts
rosrun learning_communication client 3 5
# Sum: 8
```

服务定义位于 `srv/AddTwoInts.srv`，`---` 前是两个 int64 请求参数，后是 int64 求和结果。代码还检查整数溢出和非法参数。

### 1.7 双机通信（需要两台电脑）

本节是操作步骤，仓库不宣称已完成两台实体电脑的现场验证。两台电脑位于互通网络，虚拟机可使用桥接模式；先通过 `ip -4 addr` 获取各自 IP，并双向 ping。

两端先加载 ROS 环境，然后设置以下变量。**将占位地址替换为真实地址，不要原样复制。**

主机 A：

```bash
export ROS_MASTER_URI=http://<A的IP>:11311
export ROS_IP=<A的IP>
unset ROS_HOSTNAME
roscore
```

主机 A 另一个终端同样设置变量后运行 `rosrun turtlesim turtlesim_node`。从机 B：

```bash
export ROS_MASTER_URI=http://<A的IP>:11311
export ROS_IP=<B的IP>
unset ROS_HOSTNAME
rostopic list
rostopic pub -1 /turtle1/cmd_vel geometry_msgs/Twist \
  '{linear: {x: 0.5}, angular: {z: 0.5}}'
```

本节直接使用 IP，不依赖主机名解析；如按指导书使用主机名，应在两端 `/etc/hosts` 配置对端地址。ROS 节点间也要能双向通信，只通 11311 端口不够。设置双机变量后不要再次 source `env_local.bash`，否则会重置为本机模式。

## 3. 实验二：ROS 常用组件和工具

### 2.1 launch 启动文件

```bash
roslaunch --disable-title tasknuaa_experiments two_turtles.launch
```

这会打开两个小乌龟窗口。指导书中两个节点均使用默认话题名；本示例保留此行为。新终端运行 `rosrun turtlesim turtle_teleop_key` 时，两只窗口的 turtle1 都会收到同一速度话题。结束后关闭这些节点，再继续下面的 TF 实验。

### 2.2 TF：小乌龟跟随

终端 A：

```bash
roslaunch --disable-title turtle_tf turtle_tf_demo.launch
```

终端 B：

```bash
rosrun turtlesim turtle_teleop_key __name:=keyboard
```

点击终端 B，用方向键控制第一只乌龟，第二只自动跟随。查看变换：

```bash
rosrun tf tf_monitor
rosrun tf tf_echo turtle1 turtle2
# 以上持续输出的命令用 Ctrl+C 结束后再执行下一条
mkdir -p ~/taskNUAA/results/tf
cd ~/taskNUAA/results/tf
rosrun tf view_frames
# 生成 frames.pdf
rosrun rqt_tf_tree rqt_tf_tree
```

### 2.3 rqt 日志、节点图和位置曲线

保持 TF 示例运行，在不同终端分别执行：

```bash
rqt_console
rqt_graph
rqt_plot --empty /turtle1/pose/x /turtle1/pose/y
```

rqt_graph 点击刷新按钮查看节点连接；rqt_console 显示启动后的新日志；用键盘移动乌龟后，rqt_plot 的两条坐标曲线发生变化。

也可先结束 TF 示例，再一键打开跟随示例和三个 rqt 窗口：

```bash
roslaunch --disable-title tasknuaa_experiments experiment2_qt.launch
```

若想自动产生 12 秒运动和日志，可添加 `demo_motion:=true`。自动演示期间不要同时键盘控制。

### 2.4 RViz：交互标记

```bash
roslaunch --disable-title tasknuaa_experiments experiment2_rviz.launch
```

已配置：Fixed Frame=`base_link`、Grid、Interactive Markers 的 Update Topic=`/basic_controls/update`，并选中 Interact。拖箭头移动方块，拖圆环旋转，右键部分标记打开菜单。

配置文件为 `src/tasknuaa_experiments/rviz/experiment2_markers.rviz`。

### 2.5 Gazebo 默认环境

```bash
rosrun gazebo_ros gazebo
```

左侧 Insert 添加模型；Edit → Building Editor 绘制建筑。部分在线模型需要网络。**结束这个空白 Gazebo 后，再启动下面的 TurtleBot3 世界；不要同时运行两个默认 Gazebo 实例。**

### 2.6 TurtleBot3 SLAM 与导航

每个终端先加载 `scripts/env_local.bash`；模型保持一致，默认 burger。

终端 A：

```bash
roslaunch --disable-title turtlebot3_gazebo turtlebot3_world.launch
```

终端 B：

```bash
roslaunch --disable-title turtlebot3_slam turtlebot3_slam.launch slam_methods:=gmapping
```

终端 C：

```bash
roslaunch --disable-title turtlebot3_teleop turtlebot3_teleop_key.launch
```

W/X 增加前进/后退速度，A/D 增加左/右转速度，空格或 S 停止。速度会累加，松键不会立即停车。缓慢探索，观察 RViz 中地图更新。

**停止小车，先保存地图，再结束建图：**

```bash
mkdir -p ~/taskNUAA/maps
rosrun map_server map_saver -f ~/taskNUAA/maps/my_map
```

生成 `my_map.pgm` 和 `my_map.yaml`。关闭终端 B 的 SLAM、终端 C 的键盘节点，保留终端 A 的 Gazebo，然后启动：

```bash
roslaunch --disable-title turtlebot3_navigation turtlebot3_navigation.launch \
  map_file:=$HOME/taskNUAA/maps/my_map.yaml
```

在 RViz 中：

1. 使用 **2D Pose Estimate**，在小车真实位置按下并拖出朝向，使雷达扫描与地图重合。
2. 使用 **2D Nav Goal** 在已知可行驶区域设置目标位置及朝向。
3. 观察全局路径、局部路径及小车行驶。

仓库附带在 TurtleBot3 World 生成的 `maps/my_map.*` 示例地图，可先用它验证导航。`environment_check.*` 仅是原地扫描检查地图。新场景应重新建图；重新保存 `my_map` 会覆盖示例地图。

此前仿真实测：九个采集点均到达，保存地图后的导航返回 SUCCEEDED，目标位置误差约 3.6 cm。这是一次运行记录，不保证所有环境和目标都成功。虚拟机出现图形问题时，可在启动 Gazebo/RViz 前尝试 `export LIBGL_ALWAYS_SOFTWARE=1`。

### 2.7 rosbag 记录和回放

先关闭 Gazebo、导航和 SLAM。若 Master 仍保留，执行 `rosparam set /use_sim_time false`，避免 Gazebo 停止后仿真时间不再推进。

终端 A：

```bash
rosrun turtlesim turtlesim_node
```

终端 B：

```bash
rosrun turtlesim turtle_teleop_key
```

终端 C：

```bash
mkdir -p ~/taskNUAA/bagfiles
cd ~/taskNUAA/bagfiles
rosbag record -a -O turtle_demo.bag
```

在终端 B 控制运动一段时间，终端 C 按 Ctrl+C 完成保存，然后退出键盘节点。检查并回放：

```bash
cd ~/taskNUAA/bagfiles
rosbag info turtle_demo.bag
rosservice call /reset
rosbag play turtle_demo.bag --topics /turtle1/cmd_vel
```

只回放速度指令，实时 pose 仍由仿真器产生，便于比较运动结果。与原记录的初始位姿一致时，轨迹应接近；调度与仿真时间可能带来差异。

也可在 roscore 和 turtlesim 已运行时自动记录、重置和回放：

```bash
cd ~/taskNUAA
bash scripts/rosbag_demo/run.bash
```

结果写入 `bagfiles/` 和 `results/rosbag/`，这些本地产物被 Git 忽略。

## 4. 目录和常见问题

| 路径 | 内容 |
|---|---|
| `src/learning_communication` | 实验一 C++ 节点、消息和服务 |
| `src/roscpp_tutorials` | 实验一覆盖测试的最小练习包 |
| `src/tasknuaa_experiments` | 实验二 launch、RViz 配置 |
| `scripts/` | 安装、编译及桌面终端辅助脚本 |
| `maps/` | 示例地图，YAML 使用相对图片路径 |
| `docs/` | 原运行记录及说明，历史截图不随 Git 分发 |

- 找不到包：重新编译，并在当前终端 `source scripts/env_local.bash`。
- `Unable to communicate with master`：检查 roscore 与 `ROS_MASTER_URI`。
- 小乌龟不动：点击键盘终端，不要把焦点放在仿真窗口；检查 `/use_sim_time`。
- 节点被替换/运动冲突：同名节点或多个速度发布者重复启动。关闭上一实验再运行。
- 地图丢失：退出或重启前必须执行 map_saver；Gmapping 内存地图不会自动保存。
- `scripts/slam_demo` 中的自动巡航与定位验证只针对本仓库仿真场景，不适用于真实机器人。优先使用本文的手动操作步骤。
- 原 PDF 保留在本地，仓库提供实验操作说明；同学可使用课程发放的原指导书对照。
