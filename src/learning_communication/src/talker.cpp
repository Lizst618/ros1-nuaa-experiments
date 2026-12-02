#include <ros/ros.h>
#include <std_msgs/String.h>
#include <sstream>
int main(int argc, char** argv) {
  ros::init(argc, argv, "talker");
  ros::NodeHandle nh;
  ros::Publisher pub = nh.advertise<std_msgs::String>("chatter", 10);
  ros::Rate rate(1);
  unsigned long count = 0;
  while (ros::ok()) {
    std_msgs::String message;
    std::ostringstream text;
    text << "Hello World " << count++;
    message.data = text.str();
    ROS_INFO("%s", message.data.c_str());
    pub.publish(message);
    ros::spinOnce();
    rate.sleep();
  }
  return 0;
}
