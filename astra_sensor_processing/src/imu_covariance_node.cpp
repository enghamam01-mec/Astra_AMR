#include <cmath>
#include <functional>
#include <memory>
#include <stdexcept>
#include <string>

#include "rclcpp/rclcpp.hpp"
#include "sensor_msgs/msg/imu.hpp"


class ImuCovarianceNode : public rclcpp::Node
{
public:

    // Constructor
    ImuCovarianceNode()
    : Node("imu_covariance_node")
    {
        // Declare covariance parameters for the three gyro axes
        angular_velocity_x_variance_ =
            this->declare_parameter<double>(
                "angular_velocity_x_variance", 0.0001);

        angular_velocity_y_variance_ =
            this->declare_parameter<double>(
                "angular_velocity_y_variance", 0.0001);

        angular_velocity_z_variance_ =
            this->declare_parameter<double>(
                "angular_velocity_z_variance", 0.0001);

        // Validate parameters
        validate_variance(
            "angular_velocity_x_variance",
            angular_velocity_x_variance_);

        validate_variance(
            "angular_velocity_y_variance",
            angular_velocity_y_variance_);

        validate_variance(
            "angular_velocity_z_variance",
            angular_velocity_z_variance_);

        // Create publisher
        imu_publisher_ =
            this->create_publisher<sensor_msgs::msg::Imu>(
                "/imu/cov",
                rclcpp::SensorDataQoS());

        // Create subscriber
        imu_subscriber_ =
            this->create_subscription<sensor_msgs::msg::Imu>(
                "/imu",
                rclcpp::SensorDataQoS(),
                std::bind(
                    &ImuCovarianceNode::imu_callback,
                    this,
                    std::placeholders::_1));

        // Startup information
        RCLCPP_INFO(
            this->get_logger(),
            "IMU Covariance Node started successfully.");

        RCLCPP_INFO(
            this->get_logger(),
            "X variance: %.8f",
            angular_velocity_x_variance_);

        RCLCPP_INFO(
            this->get_logger(),
            "Y variance: %.8f",
            angular_velocity_y_variance_);

        RCLCPP_INFO(
            this->get_logger(),
            "Z variance: %.8f",
            angular_velocity_z_variance_);
    }


private:

    // Validate covariance values
    void validate_variance(
        const std::string & parameter_name,
        double variance)
    {
        if (!std::isfinite(variance) || variance <= 0.0)
        {
            throw std::invalid_argument(
                parameter_name +
                " must be finite and greater than zero.");
        }
    }


    // IMU callback
    void imu_callback(
        const sensor_msgs::msg::Imu::ConstSharedPtr msg)
    {
        // Copy the original message
        auto output_msg = *msg;

        // Initialize the angular velocity covariance matrix
        output_msg.angular_velocity_covariance.fill(0.0);

        // Set diagonal covariance values
        // Index 0 = X variance
        // Index 4 = Y variance
        // Index 8 = Z variance

        output_msg.angular_velocity_covariance[0] =
            angular_velocity_x_variance_;

        output_msg.angular_velocity_covariance[4] =
            angular_velocity_y_variance_;

        output_msg.angular_velocity_covariance[8] =
            angular_velocity_z_variance_;

        // Orientation and linear acceleration are not characterised by this node.
        // A covariance of all zeros means "exactly known" to robot_localization;
        // by REP-145, -1 in element 0 means "this field is not provided".
        output_msg.orientation_covariance.fill(0.0);
        output_msg.orientation_covariance[0] = -1.0;
        output_msg.linear_acceleration_covariance.fill(0.0);
        output_msg.linear_acceleration_covariance[0] = -1.0;

        // Publish processed IMU message
        imu_publisher_->publish(output_msg);
    }


    // ROS 2 Publisher
    rclcpp::Publisher<sensor_msgs::msg::Imu>::SharedPtr
        imu_publisher_;

    // ROS 2 Subscriber
    rclcpp::Subscription<sensor_msgs::msg::Imu>::SharedPtr
        imu_subscriber_;

    // Angular velocity variance parameters
    double angular_velocity_x_variance_;
    double angular_velocity_y_variance_;
    double angular_velocity_z_variance_;
};


// Main function
int main(int argc, char * argv[])
{
    rclcpp::init(argc, argv);

    try
    {
        auto node = std::make_shared<ImuCovarianceNode>();

        rclcpp::spin(node);
    }
    catch (const std::exception & error)
    {
        RCLCPP_FATAL(
            rclcpp::get_logger("imu_covariance_node"),
            "Node failed: %s",
            error.what());

        rclcpp::shutdown();
        return 1;
    }

    rclcpp::shutdown();

    return 0;
}