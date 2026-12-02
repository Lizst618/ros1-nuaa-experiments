#include <ros/ros.h>
#include <learning_communication/AddTwoInts.h>
#include <limits>
bool add(learning_communication::AddTwoInts::Request& request,
         learning_communication::AddTwoInts::Response& response) {
  if ((request.b > 0 && request.a > std::numeric_limits<int64_t>::max() - request.b) ||
      (request.b < 0 && request.a < std::numeric_limits<int64_t>::min() - request.b)) {
    ROS_ERROR("Sum exceeds int64 range");
    return false;
  }
  response.sum = request.a + request.b;
  ROS_INFO_STREAM(request.a << " + " << request.b << " = " << response.sum);
  return true;
}
int main(int argc, char** argv) {
  ros::init(argc, argv, "add_two_ints_server");
  ros::NodeHandle nh;
  ros::ServiceServer service = nh.advertiseService("add_two_ints", add);
  ROS_INFO("Ready to add two integers");
  ros::spin();
  return 0;
}
