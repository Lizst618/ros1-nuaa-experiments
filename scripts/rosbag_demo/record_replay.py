#!/usr/bin/env python3
"""Record turtlesim motion then replay commands to a reset live simulator."""
import json, math, os, shlex, signal, subprocess, time
from pathlib import Path
import rospy
from turtlesim.msg import Pose
from std_srvs.srv import Empty
ROOT=Path(__file__).resolve().parents[2]
(ROOT / 'bagfiles').mkdir(exist_ok=True)
(ROOT / 'results/rosbag').mkdir(parents=True, exist_ok=True)
bag=ROOT/'bagfiles'/('turtlesim_'+time.strftime('%Y%m%d_%H%M%S')+'.bag')
def show(args):print('\n$ '+shlex.join(args),flush=True)
def run(args,**kw):show(args);return subprocess.run(args,check=True,**kw)
def start(args):show(args);return subprocess.Popen(args,start_new_session=True)
def stop(p):
    if p and p.poll() is None:
        os.killpg(p.pid,signal.SIGINT)
        try:p.wait(timeout=15)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid,signal.SIGTERM);p.wait(timeout=5)
rospy.init_node('rosbag_experiment',anonymous=True)
rospy.wait_for_service('/reset',timeout=30)
rospy.ServiceProxy('/reset',Empty)()
time.sleep(1)
recorder=None;driver=None
try:
    recorder=start(['rosbag','record','-a','-O',str(bag)])
    time.sleep(3)
    driver=start(['rostopic','pub','-r','10','/turtle1/cmd_vel','geometry_msgs/Twist','{linear: {x: 1.0}, angular: {z: 0.5}}'])
    time.sleep(6)
    stop(driver)
    run(['rostopic','pub','-1','/turtle1/cmd_vel','geometry_msgs/Twist','{}'],timeout=10)
    before=rospy.wait_for_message('/turtle1/pose',Pose,timeout=5)
    stop(recorder)
    info=subprocess.check_output(['rosbag','info',str(bag)],text=True)
    show(['rosbag','info',str(bag)]);print(info,flush=True)
    (ROOT/'results/rosbag/bag_info.txt').write_text(info)
    run(['rosservice','call','/reset'],timeout=10)
    time.sleep(1)
    # Replay only recorded velocity commands, so poses remain live simulator outputs.
    run(['rosbag','play',str(bag),'--topics','/turtle1/cmd_vel'],timeout=45)
    time.sleep(.5)
    after=rospy.wait_for_message('/turtle1/pose',Pose,timeout=5)
    result={'bag':str(bag),'recorded_final_pose':{'x':before.x,'y':before.y,'theta':before.theta},'replayed_final_pose':{'x':after.x,'y':after.y,'theta':after.theta},'position_error_m':math.hypot(before.x-after.x,before.y-after.y),'angle_error_rad':abs(math.atan2(math.sin(before.theta-after.theta),math.cos(before.theta-after.theta)))}
    (ROOT/'results/rosbag/result.json').write_text(json.dumps(result,indent=2))
    print('\nRecorded and replayed live poses:\n'+json.dumps(result,indent=2),flush=True)
    print('\nRecording and replay finished; turtlesim remains open.',flush=True)
finally:
    stop(driver);stop(recorder)
