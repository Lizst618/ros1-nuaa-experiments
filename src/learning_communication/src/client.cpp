#include <ros/ros.h>
#include <learning_communication/AddTwoInts.h>
#include <cerrno>
#include <cstdlib>
bool parse(const char* text, int64_t& value) {
  char* end = nullptr;
  errno = 0;
  const long long parsed = std::strtoll(text, &end, 10);
  if (errno == ERANGE || end == text || *end != '\0') return false;
  value = parsed;
  return true;
}
int main(int argc, char** argv) {
  ros::init(argc, argv, "add_two_ints_client");
  learning_communication::AddTwoInts call;
  if (argc != 3 || !parse(argv[1], call.request.a) || !parse(argv[2], call.request.b)) {
    ROS_ERROR("Usage: rosrun learning_communication client <integer a> <integer b>");
    return 1;
  }
  ros::NodeHandle nh;
  ros::ServiceClient client = nh.serviceClient<learning_communication::AddTwoInts>("add_two_ints");
  if (!client.waitForExistence(ros::Duration(5)) || !client.call(call)) {
    ROS_ERROR("Service unavailable or request failed");
    return 1;
  }
  ROS_INFO_STREAM("Sum: " << call.response.sum);
  return 0;
}
