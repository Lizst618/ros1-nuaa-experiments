# rosbag 数据记录与回放

按指导书第 28 页的小乌龟实验执行。新终端保持默认 lzc 用户标题，实际命令和输出保存在 `results/rosbag/record_replay.log`。

## 实际步骤

1. 启动 roscore 和 turtlesim。
2. 使用 `rosbag record -a -O <bag文件>` 记录所有话题。
3. 向 `/turtle1/cmd_vel` 连续发布速度，产生一段弧形轨迹，再发送零速度停止。
4. 结束记录，执行 `rosbag info` 检查数据。
5. 使用 `/reset` 服务恢复小乌龟初始状态并清除轨迹。
6. 使用 `rosbag play <bag文件> --topics /turtle1/cmd_vel` 回放速度指令，小乌龟重新运动。

回放时只发布记录中的速度话题，避免记录的 pose 覆盖实时仿真位姿，便于核对真实回放结果。

## 结果

- 数据文件：`~/taskNUAA/bagfiles/turtlesim_20261202_160917.bag`。
- 记录时长：13.3 秒；消息数：1698；速度消息数：56。
- 本次记录结束与回放结束的实时位置、朝向一致；位置差与朝向差均为 0。
- 该验证比较终点，未逐采样点比较整条轨迹。

本地截图：`../results/rosbag/replayed_turtle.png`（运行产物，不随 Git 分发）。

## 再次回放

```bash
source ~/taskNUAA/scripts/env_local.bash
rosservice call /reset
rosbag play ~/taskNUAA/bagfiles/turtlesim_20261202_160917.bag --topics /turtle1/cmd_vel
```

小乌龟和 ROS Master 当前保留运行。完整重新录制与回放可执行：

```bash
bash ~/taskNUAA/scripts/rosbag_demo/run.bash
```
