# Astra AMR Description

This package contains the robot model and the resources required to describe Astra AMR to ROS 2.

## Contents

- `urdf/`: modular Xacro model, chassis, wheels, caster, sensors, and `ros2_control` description.
- `config/controllers.yaml`: ros2_control controller-manager and differential-drive controller parameters.
- `rviz/astra_amr.rviz`: RViz2 configuration used by the simulation launcher.

## Important dependency

The `ros2_control.xacro` file resolves `controllers.yaml` from this package using the package name `astra_amr_description`.

This package provides model resources only. Gazebo world launching is in `astra_amr_gazebo` and Nav2 configuration is in `astra_amr_navigation`.
