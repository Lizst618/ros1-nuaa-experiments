#!/usr/bin/env python3
"""Move turtlesim briefly to produce position curves; publish a stop on exit."""
import time
import rospy
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose

def main():
    rospy.init_node('experiment2_curve_demo')
    rospy.wait_for_message('/turtle1/pose', Pose, timeout=20)
    pub = rospy.Publisher('/turtle1/cmd_vel', Twist, queue_size=1)
    try:
        # Allow the Qt widgets to finish loading before motion begins.
        rospy.sleep(8)
        rospy.loginfo('Qt experiment: starting 12-second turtle motion; plot pose/x and pose/y.')
        command = Twist()
        command.linear.x = 1.2
        command.angular.z = 0.8
        end = time.monotonic() + 12
        rate = rospy.Rate(20)
        while not rospy.is_shutdown() and time.monotonic() < end:
            pub.publish(command)
            rospy.loginfo_throttle(2, 'Turtle moving: linear.x=1.2, angular.z=0.8; turtle2 follows through TF.')
            rate.sleep()
    finally:
        if not rospy.is_shutdown():
            for _ in range(3):
                pub.publish(Twist())
                rospy.sleep(0.05)
            rospy.loginfo('Qt experiment: demonstration stopped. Use arrow keys in the keyboard terminal.')

if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass
