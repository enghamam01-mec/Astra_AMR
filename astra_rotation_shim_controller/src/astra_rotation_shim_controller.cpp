#include "astra_rotation_shim_controller/astra_rotation_shim_controller.hpp"

#include <algorithm>
#include <cmath>
#include <stdexcept>
#include <mutex>
#include <string>

#include "nav2_util/node_utils.hpp"
#include "nav2_costmap_2d/cost_values.hpp"
#include "pluginlib/class_list_macros.hpp"
#include "tf2/utils.h"

namespace astra_rotation_shim_controller
{

// Upper bound for the creep speed while turning. Raised from 0.08 to 0.3 m/s:
// the arc collision check below, not a tiny constant, is what keeps this safe.
static constexpr double kMaxTranslationSpeed = 0.3;

void AstraRotationShimController::configure(
  const rclcpp_lifecycle::LifecycleNode::WeakPtr & parent,
  std::string name,
  std::shared_ptr<tf2_ros::Buffer> tf,
  std::shared_ptr<nav2_costmap_2d::Costmap2DROS> costmap_ros)
{
  // Configure the original Rotation Shim Controller first.
  RotationShimController::configure(parent, name, tf, costmap_ros);

  auto node = parent.lock();

  if (!node) {
    throw std::runtime_error("Failed to access lifecycle node");
  }

  // Declare custom parameters.
  nav2_util::declare_parameter_if_not_declared(
    node,
    name + ".translation_speed",
    rclcpp::ParameterValue(0.03));

  nav2_util::declare_parameter_if_not_declared(
    node,
    name + ".max_cost_threshold",
    rclcpp::ParameterValue(254.0));

  node->get_parameter(
    name + ".translation_speed",
    translation_speed_);

  node->get_parameter(
    name + ".max_cost_threshold",
    max_cost_threshold_);

  if (!std::isfinite(translation_speed_) ||
      translation_speed_ < 0.0 ||
      translation_speed_ > kMaxTranslationSpeed)
  {
    throw std::runtime_error(
      "translation_speed must be between 0.0 and 0.3 m/s");
  }

  if (!std::isfinite(max_cost_threshold_) ||
      max_cost_threshold_ <= 0.0)
  {
    throw std::runtime_error(
      "max_cost_threshold must be positive");
  }

  RCLCPP_INFO(
    node->get_logger(),
    "Astra Rotation Shim configured. Translation speed: %.3f m/s",
    translation_speed_);
}


geometry_msgs::msg::TwistStamped
AstraRotationShimController::computeVelocityCommands(
  const geometry_msgs::msg::PoseStamped & pose,
  const geometry_msgs::msg::Twist & velocity,
  nav2_core::GoalChecker * goal_checker)
{
  // Get the original Rotation Shim command.
  auto cmd_vel =
    RotationShimController::computeVelocityCommands(
      pose, velocity, goal_checker);

  // Add linear movement only during initial path alignment.
  if (!in_rotation_ ||
      std::abs(cmd_vel.twist.angular.z) < 1e-4 ||
      translation_speed_ <= 0.0)
  {
    return cmd_vel;
  }

  // Check the combined linear + angular trajectory.
  const bool safe = isArcCollisionFree(
    pose,
    translation_speed_,
    cmd_vel.twist.angular.z);

  if (safe) {
    cmd_vel.twist.linear.x = translation_speed_;
  } else {
    // Keep the original in-place rotation if the arc is unsafe.
    cmd_vel.twist.linear.x = 0.0;

    RCLCPP_DEBUG(
      logger_,
      "Forward motion during rotation blocked by collision checking.");
  }

  return cmd_vel;
}


bool AstraRotationShimController::isArcCollisionFree(
  const geometry_msgs::msg::PoseStamped & pose,
  double linear_speed,
  double angular_speed)
{
  if (!costmap_ros_ || !collision_checker_) {
    return false;
  }

  auto * costmap = costmap_ros_->getCostmap();

  // Lock the costmap while checking the predicted trajectory.
  std::unique_lock<nav2_costmap_2d::Costmap2D::mutex_t> lock(
    *(costmap->getMutex()));

  double x = pose.pose.position.x;
  double y = pose.pose.position.y;
  double yaw = tf2::getYaw(pose.pose.orientation);

  const double dt = std::max(control_duration_, 0.02);

  double elapsed = 0.0;

  const auto footprint = costmap_ros_->getRobotFootprint();

  while (elapsed < simulate_ahead_time_) {

    const double step = std::min(
      dt,
      simulate_ahead_time_ - elapsed);

    const double next_yaw = yaw + angular_speed * step;

    // Unicycle / differential-drive motion model.
    if (std::abs(angular_speed) > 1e-5) {

      x += (linear_speed / angular_speed) *
        (std::sin(next_yaw) - std::sin(yaw));

      y -= (linear_speed / angular_speed) *
        (std::cos(next_yaw) - std::cos(yaw));

    } else {

      x += linear_speed * std::cos(yaw) * step;
      y += linear_speed * std::sin(yaw) * step;
    }

    yaw = next_yaw;
    elapsed += step;

    const double footprint_cost =
      collision_checker_->footprintCostAtPose(
        x,
        y,
        yaw,
        footprint);

    // NO_INFORMATION (255) is >= max_cost_threshold_ and is rejected below,
    // so unknown space is already treated conservatively.
    // Reject trajectories entering lethal or higher-cost cells.
    if (footprint_cost < 0.0 || footprint_cost >= max_cost_threshold_) {
      return false;
    }
  }

  return true;
}

}  // namespace astra_rotation_shim_controller


PLUGINLIB_EXPORT_CLASS(
  astra_rotation_shim_controller::AstraRotationShimController,
  nav2_core::Controller)
