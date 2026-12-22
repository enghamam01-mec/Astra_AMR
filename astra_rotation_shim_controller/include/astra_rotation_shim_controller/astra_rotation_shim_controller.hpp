#ifndef ASTRA_ROTATION_SHIM_CONTROLLER_HPP_
#define ASTRA_ROTATION_SHIM_CONTROLLER_HPP_

#include "nav2_rotation_shim_controller/nav2_rotation_shim_controller.hpp"

namespace astra_rotation_shim_controller
{

class AstraRotationShimController
  : public nav2_rotation_shim_controller::RotationShimController
{
public:

  void configure(
    const rclcpp_lifecycle::LifecycleNode::WeakPtr & parent,
    std::string name,
    std::shared_ptr<tf2_ros::Buffer> tf,
    std::shared_ptr<nav2_costmap_2d::Costmap2DROS> costmap_ros)
    override;

  geometry_msgs::msg::TwistStamped computeVelocityCommands(
    const geometry_msgs::msg::PoseStamped & pose,
    const geometry_msgs::msg::Twist & velocity,
    nav2_core::GoalChecker * goal_checker)
    override;

private:

  bool isArcCollisionFree(
    const geometry_msgs::msg::PoseStamped & pose,
    double linear_speed,
    double angular_speed);

  double translation_speed_{0.03};  // creep speed while turning, [0, 0.3] m/s
  double max_cost_threshold_{254.0};
};

}  // namespace astra_rotation_shim_controller

#endif
