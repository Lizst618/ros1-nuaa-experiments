#!/usr/bin/env python3
"""Rebuild the map in simulation using move_base and live Gmapping data."""
import math,time,json,subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
(ROOT / 'results/slam').mkdir(parents=True, exist_ok=True)
(ROOT / 'maps').mkdir(exist_ok=True)
import rospy,actionlib,tf
from nav_msgs.msg import OccupancyGrid
from move_base_msgs.msg import MoveBaseAction,MoveBaseGoal
rospy.init_node('recover_mapping')
if not rospy.get_param('/use_sim_time',False):raise SystemExit('Simulation only')
client=actionlib.SimpleActionClient('move_base',MoveBaseAction)
if not client.wait_for_server(rospy.Duration(60)):raise SystemExit('move_base unavailable')
listener=tf.TransformListener()
def save():
 r=subprocess.run(['rosrun','map_server','map_saver','-f',str(ROOT / 'maps/my_map')],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=20)
 print(r.stdout,flush=True)
 if r.returncode:raise RuntimeError('map saving failed')
 listener.waitForTransform('map','base_footprint',rospy.Time(0),rospy.Duration(10))
 xyz,q=listener.lookupTransform('map','base_footprint',rospy.Time(0))
 (ROOT / 'results/slam/mapping_state.json').write_text(json.dumps({'position':xyz,'orientation':q},indent=2))
rospy.wait_for_message('/map',OccupancyGrid,timeout=30)
save()
# Points in free corridors inside TurtleBot3 World's perimeter.
goals=[(-1.55,-.5),(-1.55,.55),(-.55,.55),(.55,.55),(1.55,.55),(1.55,-.55),(.55,-.55),(-.55,-.55),(-1.55,-.55)]
try:
 for x,y in goals:
  goal=MoveBaseGoal();goal.target_pose.header.frame_id='map';goal.target_pose.header.stamp=rospy.Time.now()
  goal.target_pose.pose.position.x=x;goal.target_pose.pose.position.y=y;goal.target_pose.pose.orientation.w=1
  print('Mapping goal:',x,y,flush=True);client.send_goal(goal)
  deadline=time.monotonic()+75
  while not rospy.is_shutdown() and time.monotonic()<deadline:
   if client.get_state() not in (0,1):break
   time.sleep(.5)
  status=client.get_state()
  if status in (0,1):client.cancel_goal();time.sleep(1)
  print('Goal state:',status,flush=True)
  save()
 print('Mapping run completed; map saved.',flush=True)
finally:
 client.cancel_all_goals()
 save()
