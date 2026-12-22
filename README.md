# Astra AMR

A modular Differential-Drive Autonomous Mobile Robot software project built with **ROS 2 Humble**, **Gazebo Fortress**, **ros2_control**, **SLAM Toolbox**, **Nav2**, and **robot_localization**.

> This repository is organized as a ROS 2 multi-package workspace. Each package has a clear responsibility, allowing the robot model, simulation, navigation, sensor processing, and custom controller to be developed independently.

## Project Overview

Astra AMR is a differential-drive autonomous mobile robot platform equipped with a 2D LiDAR and an IMU.

The software architecture includes a Xacro-based robot model, Gazebo Fortress simulation, wheel control, IMU covariance processing, EKF odometry fusion, SLAM mapping, AMCL localization, Nav2 navigation, and a custom Nav2 Rotation Shim controller.

The project supports multiple simulated environments, including an indoor test environment, a factory environment, and a multi-floor company environment. Each environment has its corresponding navigation map included in the repository.

## Software Stack

- Ubuntu 22.04 LTS
- ROS 2 Humble
- Gazebo Fortress (`ros_gz_sim` / `ros_gz_bridge`)
- C++17 and Python 3
- URDF / Xacro
- `ros2_control` and `gz_ros2_control`
- RViz2
- SLAM Toolbox
- Nav2 (Smac Planner and DWB controller)
- `robot_localization` (EKF)

## Repository Structure

```text
Astra_AMR/
├── astra_amr/                         # ROS 2 meta-package
├── astra_amr_description/             # URDF/Xacro, ros2_control config, RViz
├── astra_amr_gazebo/                  # Gazebo launch, SDF worlds, world tools
├── astra_amr_navigation/              # Nav2/SLAM config, launch, and maps
├── astra_sensor_processing/           # IMU covariance processing and EKF config
├── astra_rotation_shim_controller/    # Custom Nav2 controller plugin
├── astra_amr_bringup/                 # Top-level bringup and teleop launch files
├── docs/                              # Architecture and project documentation
├── README.md
└── .gitignore
```

### Package Responsibilities

| Package | Responsibility |
|---|---|
| `astra_amr` | Meta-package collecting the project packages. |
| `astra_amr_description` | Robot Xacro model, ros2_control description/configuration, and RViz configuration. |
| `astra_amr_gazebo` | Gazebo Fortress worlds, simulation launch, world-generation tools, and environment previews. |
| `astra_amr_navigation` | SLAM Toolbox parameters, Nav2 configuration, navigation launch, and packaged maps. |
| `astra_sensor_processing` | IMU covariance processing node and EKF configuration/launch. |
| `astra_rotation_shim_controller` | Custom Nav2 controller plugin that adds collision-checked forward creep during initial heading alignment. |
| `astra_amr_bringup` | Full simulation/navigation launch and keyboard teleoperation launch. |

## Hardware Context

The current robot description models Astra as a differential-drive platform.

The Xacro model includes the chassis, two drive wheels, caster assembly, LiDAR, IMU, and `gz_ros2_control` integration.

Physical motor and sensor performance must be validated on the actual hardware separately from Gazebo simulation.

## Prerequisites

Install ROS 2 Humble and the ROS 2 development tools for Ubuntu 22.04.

The project also requires the ROS packages used by its package manifests, including:

- `ros-humble-ros-gz-sim`
- `ros-humble-ros-gz-bridge`
- `ros-humble-gz-ros2-control`
- `ros-humble-ros2-control`
- `ros-humble-ros2-controllers`
- `ros-humble-navigation2`
- `ros-humble-nav2-bringup`
- `ros-humble-nav2-smac-planner`
- `ros-humble-slam-toolbox`
- `ros-humble-robot-localization`
- `ros-humble-xacro`
- `ros-humble-rviz2`
- `ros-humble-teleop-twist-keyboard`
- `python3-colcon-common-extensions`

The world and map generation tools additionally use NumPy, SciPy, and Pillow.

## Build

Create or use a ROS 2 workspace and place this repository inside its `src` directory.

Build the workspace from its root:

```bash
source /opt/ros/humble/setup.bash

cd ~/astra_amr_ws

rosdep install --from-paths src --ignore-src -r -y

colcon build --symlink-install

source install/setup.bash
```

To build only the Astra meta-package and its dependencies:

```bash
colcon build --symlink-install --packages-up-to astra_amr
```

## Run

### Full Simulation and Navigation

The indoor environment is the default environment.

To launch the complete Astra AMR simulation and navigation stack:

```bash
ros2 launch astra_amr_bringup bringup.launch.py
```

This starts the indoor Gazebo world, robot simulation, sensor processing, EKF, map server, AMCL, and Nav2.

To explicitly select another environment, use the following commands.

**Factory environment:**

```bash
ros2 launch astra_amr_bringup bringup.launch.py world:=astra_factory
```

**Company environment:**

```bash
ros2 launch astra_amr_bringup bringup.launch.py world:=astra_company
```

**Company floor 1:**

```bash
ros2 launch astra_amr_bringup bringup.launch.py world:=astra_company floor:=1
```

**Company floor 2:**

```bash
ros2 launch astra_amr_bringup bringup.launch.py world:=astra_company floor:=2
```

### Simulation Only

To launch Gazebo and the robot simulation without starting Nav2:

```bash
ros2 launch astra_amr_gazebo gazebo.launch.py
```

To select a specific world:

```bash
ros2 launch astra_amr_gazebo gazebo.launch.py world:=astra_indoor_world
```

### Navigation Only

When the robot simulation and its sensor/odometry topics are already running:

```bash
ros2 launch astra_amr_navigation navigation.launch.py
```

The default indoor map is loaded automatically.

To select another environment:

```bash
ros2 launch astra_amr_navigation navigation.launch.py world:=astra_factory
```

An external map can also be specified manually:

```bash
ros2 launch astra_amr_navigation navigation.launch.py map:=/absolute/path/to/map.yaml
```

### Keyboard Teleoperation

```bash
ros2 launch astra_amr_bringup teleop.launch.py
```

## Maps and Environments

The repository includes three simulated environments and their corresponding navigation maps.

| Environment | World | Included map |
|---|---|---|
| Indoor test | `astra_indoor_world` | `astra_indoor_world.yaml` / `astra_indoor_world.pgm` |
| Factory | `astra_factory` | `astra_factory.yaml` / `astra_factory.pgm` |
| Company floor 0 | `astra_company`, `floor:=0` | `astra_company.yaml` / `astra_company.pgm` |
| Company floor 1 | `astra_company`, `floor:=1` | `astra_company_floor1.yaml` / `.pgm` |
| Company floor 2 | `astra_company`, `floor:=2` | `astra_company_floor2.yaml` / `.pgm` |

All navigation maps are stored in:

```text
astra_amr_navigation/maps/
```

The repository also contains the saved SLAM session files for the indoor environment:

```text
astra_world_session_clean_01.data
astra_world_session_clean_01.posegraph
```

These files preserve the SLAM session data and are separate from the occupancy-grid maps used by Nav2 Map Server.

The factory and company worlds/maps can be regenerated using the deterministic Python world-generation scripts.

Run the following command from the repository root after installing NumPy, SciPy, and Pillow:

```bash
python3 astra_amr_gazebo/tools/generate_worlds.py
```

## Architecture

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for package boundaries and the runtime data flow.

## Development Notes

- The Nav2 parameter file in `astra_amr_navigation/config/nav2_params.yaml` is the source of truth for the current navigation configuration.
- The custom controller is loaded through pluginlib by `controller_server`.
- `astra_sensor_processing` republishes `/imu` as `/imu/cov`; the EKF configuration consumes `/imu/cov` and `/odom`.
- The indoor environment is the default world for the full bringup launch.
- Each supported environment has a corresponding packaged map.
- Build artifacts, local logs, nested `.git` directories, and machine-specific paths are not part of this repository.

## GitHub Upload

See [`docs/GITHUB_UPLOAD.md`](docs/GITHUB_UPLOAD.md) for instructions on creating the GitHub repository and pushing this source tree from your own GitHub account.

## License

No open-source license has been selected for this project yet. Until a license is added, the repository should be treated as all-rights-reserved; public visibility alone does not grant reuse rights.

## Author

**Hamam Elhassin**
