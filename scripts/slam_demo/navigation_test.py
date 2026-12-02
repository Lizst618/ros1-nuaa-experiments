#!/usr/bin/env python3
"""Initialize AMCL from the saved SLAM pose and test an actual navigation goal."""
import json,time,math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
(ROOT / 'results/slam').mkdir(parents=True, exist_ok=True)
(ROOT / 'maps').mkdir(exist_ok=True)
import rospy,actionlib,tf
from geometry_msgs.msg import PoseWithCovarianceStamped
from move_base_msgs.msg import MoveBaseAction,MoveBaseGoal
from nav_msgs.msg import Path as NavPath
rospy.init_node('navigation_test')
if not rospy.get_param('/use_sim_time',False):raise SystemExit('Simulation only')
state=json.loads((ROOT / 'results/slam/mapping_state.json').read_text())
pub=rospy.Publisher('/initialpose',PoseWithCovarianceStamped,queue_size=1,latch=True)
msg=PoseWithCovarianceStamped();msg.header.frame_id='map'
msg.pose.pose.position.x=state['position'][0];msg.pose.pose.position.y=state['position'][1]
q=state['orientation'];msg.pose.pose.orientation.x=q[0];msg.pose.pose.orientation.y=q[1];msg.pose.pose.orientation.z=q[2];msg.pose.pose.orientation.w=q[3]
msg.pose.covariance[0]=.04;msg.pose.covariance[7]=.04;msg.pose.covariance[35]=.04
for _ in range(5):msg.header.stamp=rospy.Time.now();pub.publish(msg);time.sleep(.5)
pose=rospy.wait_for_message('/amcl_pose',PoseWithCovarianceStamped,timeout=30)
print('AMCL initialized:',pose.pose.pose.position,flush=True)
client=actionlib.SimpleActionClient('move_base',MoveBaseAction)
if not client.wait_for_server(rospy.Duration(40)):raise RuntimeError('move_base unavailable')
plan_stats={'largest_plan_points':0}
def plan(m):
 if len(m.poses)>plan_stats['largest_plan_points']:
  plan_stats['largest_plan_points']=len(m.poses)
rospy.Subscriber('/move_base/NavfnROS/plan',NavPath,plan)
goal=MoveBaseGoal();goal.target_pose.header.frame_id='map';goal.target_pose.header.stamp=rospy.Time.now()
goal.target_pose.pose.position.x=1.5;goal.target_pose.pose.position.y=.55;goal.target_pose.pose.orientation.w=1
print('Navigation target: map (1.50, 0.55), yaw=0',flush=True)
client.send_goal(goal)
deadline=time.monotonic()+120
while not rospy.is_shutdown() and time.monotonic()<deadline and client.get_state() in (0,1):time.sleep(.5)
status=client.get_state()
if status in (0,1):client.cancel_goal()
l=tf.TransformListener();l.waitForTransform('map','base_footprint',rospy.Time(0),rospy.Duration(15))
pos,q=l.lookupTransform('map','base_footprint',rospy.Time(0))
result={'goal':[1.5,.55],'action_state':status,'success':status==3,'final_position':pos,'distance_to_goal':math.hypot(pos[0]-1.5,pos[1]-.55),**plan_stats}
(ROOT / 'results/slam/navigation_result.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2),flush=True)
if status!=3:raise RuntimeError('Navigation did not reach SUCCEEDED')
print('Navigation SUCCEEDED. Use RViz 2D Nav Goal to select another target.',flush=True)
