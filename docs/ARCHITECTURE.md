# Astra AMR Software Architecture

## Package dependency view

```text
                         astra_amr (meta-package)
                                  |
      +---------------------------+---------------------------+
      |             |             |            |               |
      v             v             v            v               v
 description     gazebo       navigation   sensor_processing  rotation_shim
      ^             |             |             |               ^
      |             |             +-------------+---------------+
      |             |                           |
      +-------------+                           |
                    \                           /
                     \                         /
                      v                       v
                         astra_amr_bringup
```

`astra_amr_bringup` is the user-facing launch package. It composes simulation and navigation launch files; the packages remain independently launchable for debugging.

## Runtime data flow

```text
Gazebo Fortress
   |-- LiDAR ------------------------------> /scan
   |-- IMU --------------------------------> /imu
   |-- ros2_control differential drive ----> /odom and wheel joints
   |
   +--> ros_gz_bridge

/imu --> astra_sensor_processing/imu_covariance_node --> /imu/cov
/odom + /imu/cov --> robot_localization EKF --> /odometry/filtered + odom TF

/map + /scan + TF --> Nav2 Costmaps --> Smac Planner --> DWB Controller
                                               ^             |
                                               |             v
                                  Astra Rotation Shim --> velocity output

Robot model and frames: astra_amr_description
Worlds and simulation entry point: astra_amr_gazebo
Top-level orchestration: astra_amr_bringup
```

## Design principles

1. **Single responsibility:** robot description, simulation, navigation, sensor processing, and custom controller have separate packages.
2. **Package-share paths:** launch files resolve resources through the ament index instead of hard-coded paths in a user's home directory.
3. **Independent debugging:** Gazebo and navigation can be launched separately; the top-level bringup is a convenience layer.
4. **Reproducible build:** package manifests declare dependencies and colcon builds the workspace from source.
