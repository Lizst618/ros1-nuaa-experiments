#!/usr/bin/env python3
"""Mapping patrol for the installed TurtleBot3 World simulation only."""
import math, time, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
(ROOT / 'results/slam').mkdir(parents=True, exist_ok=True)
(ROOT / 'maps').mkdir(exist_ok=True)
import rospy
from nav_msgs.msg import Odometry, OccupancyGrid
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from tf.transformations import euler_from_quaternion
rospy.init_node('mapping_patrol')
if not rospy.get_param('/use_sim_time',False):
    raise SystemExit('Simulation only: /use_sim_time must be true')
state={}
def odom(m): state['pose']=m.pose.pose;state['time']=time.monotonic()
def scan(m): state['scan']=m
rospy.Subscriber('/odom',Odometry,odom)
rospy.Subscriber('/scan',LaserScan,scan)
pub=rospy.Publisher('/cmd_vel',Twist,queue_size=1)
rospy.wait_for_message('/odom',Odometry,timeout=20)
rospy.wait_for_message('/scan',LaserScan,timeout=20)
rate=rospy.Rate(15)
waypoints=[(-2.,1.8),(1.8,1.8),(1.8,-1.8),(-2.,-1.8),(-2.,-.5)]
try:
    for gx,gy in waypoints:
        print('Mapping waypoint: x=%.2f y=%.2f'%(gx,gy),flush=True)
        deadline=time.monotonic()+100
        while not rospy.is_shutdown():
            if time.monotonic()>deadline:raise RuntimeError('Waypoint timeout')
            if time.monotonic()-state.get('time',0)>2:raise RuntimeError('Odometry stale')
            p=state['pose'];q=p.orientation
            yaw=euler_from_quaternion([q.x,q.y,q.z,q.w])[2]
            dx,dy=gx-p.position.x,gy-p.position.y
            dist=math.hypot(dx,dy)
            if dist<.12:break
            err=math.atan2(math.sin(math.atan2(dy,dx)-yaw),math.cos(math.atan2(dy,dx)-yaw))
            cmd=Twist();cmd.angular.z=max(-.65,min(.65,1.5*err))
            if abs(err)<.25:
                s=state['scan'];front=[]
                for i,r in enumerate(s.ranges):
                    a=s.angle_min+i*s.angle_increment
                    if abs(math.atan2(math.sin(a),math.cos(a)))<.35 and math.isfinite(r) and r>s.range_min:front.append(r)
                if front and min(front)<.3:raise RuntimeError('Obstacle ahead; stopping patrol')
                cmd.linear.x=min(.20,.6*dist)
            pub.publish(cmd);rate.sleep()
        print('Reached mapping waypoint',flush=True)
    grid=rospy.wait_for_message('/map',OccupancyGrid,timeout=10)
    print('Mapping complete: known cells=%d of %d'%(sum(v>=0 for v in grid.data),len(grid.data)),flush=True)
finally:
    for _ in range(3):pub.publish(Twist());time.sleep(.1)
    p=state.get('pose')
    if p:
        (ROOT / 'results/slam/patrol_final_pose.json').write_text(json.dumps({'x':p.position.x,'y':p.position.y,'q':[p.orientation.x,p.orientation.y,p.orientation.z,p.orientation.w]},indent=2))
