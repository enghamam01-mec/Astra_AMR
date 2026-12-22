# Astra Sensor Processing

ROS 2 C++17 sensor-processing package.

## Components

- `imu_covariance_node`: subscribes to `/imu`, applies configured angular-velocity covariance values, and republishes `/imu/cov` using SensorDataQoS.
- `config/ekf.yaml`: `robot_localization` EKF configuration used by the Astra navigation launch.
- `launch/ekf.launch.py`: starts `ekf_node` with the package configuration.

## Build

```bash
cd <workspace>
colcon build --symlink-install --packages-select astra_sensor_processing
source install/setup.bash
```

## Run the IMU covariance node

```bash
ros2 run astra_sensor_processing imu_covariance_node
```

The node requires a publisher on `/imu`.
