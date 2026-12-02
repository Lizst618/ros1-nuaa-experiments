#include <ros/ros.h>
#include <std_msgs/String.h>
void receive(const std_msgs::String::ConstPtr& message) {
  ROS_INFO("Received: %s", message->data.c_str());
}
int main(int argc, char** argv) {
  ros::init(argc, argv, "listener");
  ros::NodeHandle nh;
  ros::Subscriber sub = nh.subscribe("chatter", 10, receive);
  ros::spin();
  return 0;
}
