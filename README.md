<div align="center">

# Astra AMR

### Autonomous Mobile Robot | ROS 2 Humble | Gazebo Fortress

A modular differential-drive Autonomous Mobile Robot platform featuring simulation, sensor fusion, SLAM, autonomous navigation, and a custom Nav2 controller.

<br>

![ROS 2 Humble](https://img.shields.io/badge/ROS_2-Humble-22314E?style=for-the-badge&logo=ros)
![Gazebo Fortress](https://img.shields.io/badge/Gazebo-Fortress-orange?style=for-the-badge)
![C++17](https://img.shields.io/badge/C++-17-00599C?style=for-the-badge&logo=cplusplus)
![Python 3](https://img.shields.io/badge/Python-3-3776AB?style=for-the-badge&logo=python)
![Ubuntu 22.04](https://img.shields.io/badge/Ubuntu-22.04-E95420?style=for-the-badge&logo=ubuntu)
![Navigation](https://img.shields.io/badge/Navigation-Nav2-green?style=for-the-badge)

[Overview](#overview) •
[Architecture](#system-architecture) •
[Environments](#simulation-environments) •
[Installation](#installation) •
[Run](#running-astra-amr)

</div>

---

## Overview

**Astra AMR** is a modular Autonomous Mobile Robot software project built around a differential-drive mobile platform equipped with a 2D LiDAR and an IMU.

The project integrates robot modeling, physics-based simulation, sensor processing, odometry fusion, SLAM, localization, and autonomous navigation within a ROS 2 architecture.

The main objective is to develop a reusable and modular AMR software platform in which each subsystem can be developed, tested, and maintained independently.

### Key Features

- Differential-drive robot modeled using URDF and Xacro.
- Gazebo Fortress simulation with multiple environments.
- Robot motion control using `ros2_control`.
- 2D LiDAR and IMU sensor integration.
- IMU covariance processing.
- EKF-based sensor fusion using `robot_localization`.
- SLAM Toolbox configuration for mapping.
- AMCL-based localization.
- Autonomous navigation using Nav2.
- SmacPlanner2D global planner.
- DWB local planner.
- Custom Nav2 Rotation Shim controller with collision-checked forward creep.

---

## Software Stack

| Component | Technology |
|---|---|
| Operating System | Ubuntu 22.04 LTS |
| Robotics Middleware | ROS 2 Humble |
| Simulation | Gazebo Fortress |
| Robot Description | URDF / Xacro |
| Robot Control | ros2_control |
| Simulation Integration | gz_ros2_control |
| Visualization | RViz2 |
| Sensor Processing | C++ / ROS 2 |
| Localization | AMCL |
| Sensor Fusion | robot_localization (EKF) |
| Mapping | SLAM Toolbox |
| Global Planner | SmacPlanner2D |
| Local Controller | DWB |
| Custom Controller | Astra Rotation Shim |

---

## System Architecture

Astra AMR is organized into independent ROS 2 packages with clearly defined responsibilities.

### Runtime Data Flow

```mermaid
flowchart TB
    subgraph SIM["Simulation Layer"]
        GZ["Gazebo Fortress"]
        LIDAR["2D LiDAR"]
        IMU["IMU"]
        DRIVE["Differential Drive"]
        GZ --> LIDAR
        GZ --> IMU
        GZ --> DRIVE
    end

    subgraph SENSORS["Sensor Processing"]
        LPROC["IMU Covariance Node"]
        EKF["robot_localization EKF"]
        LIDAR --> SCAN["/scan"]
        IMU --> RAW["/imu"]
        RAW --> LPROC
        LPROC --> COV["/imu/cov"]
        DRIVE --> ODOM["/odom"]
        ODOM --> EKF
        COV --> EKF
    end

    subgraph NAV["Localization and Navigation"]
        MAP["Map Server"]
        AMCL["AMCL"]
        COST["Nav2 Costmaps"]
        SMAC["SmacPlanner2D"]
        ROT["Astra Rotation Shim"]
        DWB["DWB Local Planner"]

        MAP --> AMCL
        SCAN --> AMCL
        EKF --> FILTERED["/odometry/filtered"]
        FILTERED --> AMCL
        AMCL --> COST
        MAP --> COST
        SCAN --> COST
        COST --> SMAC
        SMAC --> ROT
        ROT --> DWB
    end

    DWB --> CMD["Velocity Commands"]
    CMD --> DRIVE
```

### ROS 2 Package Structure

```text
Astra_AMR/
│
├── astra_amr/
│
├── astra_amr_description/
│   ├── urdf/
│   ├── config/
│   └── rviz/
│
├── astra_amr_gazebo/
│   ├── worlds/
│   ├── launch/
│   ├── tools/
│   └── docs/
│
├── astra_amr_navigation/
│   ├── config/
│   ├── launch/
│   └── maps/
│
├── astra_sensor_processing/
│   ├── config/
│   ├── launch/
│   └── src/
│
├── astra_rotation_shim_controller/
│   ├── include/
│   └── src/
│
├── astra_amr_bringup/
│   └── launch/
│
└── docs/
```

### Package Responsibilities

| Package | Description |
|---|---|
| `astra_amr` | ROS 2 meta-package. |
| `astra_amr_description` | Robot model, Xacro files, controllers configuration, and RViz settings. |
| `astra_amr_gazebo` | Gazebo worlds, simulation launch, and environment generation tools. |
| `astra_amr_navigation` | Nav2 and SLAM configuration, navigation launch, and maps. |
| `astra_sensor_processing` | IMU covariance processing and EKF configuration. |
| `astra_rotation_shim_controller` | Custom Nav2 Rotation Shim controller plugin. |
| `astra_amr_bringup` | Main launch entry point and keyboard teleoperation. |

---

## Simulation Environments

Astra AMR includes three simulated environments with corresponding navigation maps.

### 1. Indoor Test Environment

World: `astra_indoor_world`

Default environment for the complete simulation and navigation workflow.

Map: `astra_indoor_world.yaml`

### 2. Factory Environment

World: `astra_factory`

![Factory Environment Plan](astra_amr_gazebo/docs/astra_factory_plan.png)

### 3. Company Environment

World: `astra_company`

**Floor 0**

![Company Floor 0](astra_amr_gazebo/docs/astra_company_floor0_plan.png)

**Floor 1**

![Company Floor 1](astra_amr_gazebo/docs/astra_company_floor1_plan.png)

**Floor 2**

![Company Floor 2](astra_amr_gazebo/docs/astra_company_floor2_plan.png)

### Packaged Maps

| Environment | Map |
|---|---|
| Indoor | `astra_indoor_world.yaml` |
| Factory | `astra_factory.yaml` |
| Company Floor 0 | `astra_company.yaml` |
| Company Floor 1 | `astra_company_floor1.yaml` |
| Company Floor 2 | `astra_company_floor2.yaml` |

All maps are stored in:

`astra_amr_navigation/maps/`

---

## Installation

### Prerequisites

- Ubuntu 22.04 LTS.
- ROS 2 Humble.
- Gazebo Fortress.
- `colcon` build tools.
- Dependencies declared in the ROS 2 package manifests.

Install the workspace dependencies:

```bash
sudo apt update

sudo apt install python3-colcon-common-extensions python3-rosdep

sudo rosdep init
rosdep update
```

### Clone the Repository

```bash
mkdir -p ~/astra_amr_ws/src

cd ~/astra_amr_ws/src

git clone https://github.com/enghamam01-mec/Astra_AMR.git
```

### Install Dependencies and Build

```bash
source /opt/ros/humble/setup.bash

cd ~/astra_amr_ws

rosdep install --from-paths src --ignore-src -r -y

colcon build --symlink-install

source install/setup.bash
```

---

## Running Astra AMR

### Full Simulation and Navigation

The indoor environment is the default.

```bash
ros2 launch astra_amr_bringup bringup.launch.py
```

This launches the simulation and navigation workflow, including Gazebo, robot spawning, sensor processing, EKF, Map Server, AMCL, and Nav2.

### Factory Environment

```bash
ros2 launch astra_amr_bringup bringup.launch.py world:=astra_factory
```

### Company Environment

```bash
ros2 launch astra_amr_bringup bringup.launch.py world:=astra_company
```

For Floor 1:

```bash
ros2 launch astra_amr_bringup bringup.launch.py world:=astra_company floor:=1
```

For Floor 2:

```bash
ros2 launch astra_amr_bringup bringup.launch.py world:=astra_company floor:=2
```

### Simulation Only

```bash
ros2 launch astra_amr_gazebo gazebo.launch.py
```

### Navigation Only

When Gazebo, the robot, and its sensor/odometry topics are already running:

```bash
ros2 launch astra_amr_navigation navigation.launch.py
```

### Keyboard Teleoperation

```bash
ros2 launch astra_amr_bringup teleop.launch.py
```

---

## Navigation Configuration

The current Nav2 configuration is maintained in:

`astra_amr_navigation/config/nav2_params.yaml`

The navigation stack uses:

- **AMCL** for robot localization.
- **SmacPlanner2D** for global path planning.
- **DWB** as the primary local planner.
- **Astra Rotation Shim** as a custom controller wrapper.
- **Costmaps** for static and dynamic obstacle representation.
- **robot_localization EKF** for odometry and IMU fusion.

The custom Rotation Shim controller introduces collision-checked forward movement during initial heading alignment, while using DWB as its primary local controller.

---

## SLAM Session Data

The repository includes saved indoor SLAM session files:

```text
astra_world_session_clean_01.data
astra_world_session_clean_01.posegraph
```

These files are retained separately from the occupancy-grid maps used by Nav2.

SLAM Toolbox parameters are available in:

`astra_amr_navigation/config/mapper_params_online_async.yaml`

---

## Documentation

Additional project documentation:

- [System Architecture](docs/ARCHITECTURE.md)
- [GitHub Upload Instructions](docs/GITHUB_UPLOAD.md)
- [Bringup Package](astra_amr_bringup/README.md)
- [Navigation Package](astra_amr_navigation/README.md)
- [Gazebo Package](astra_amr_gazebo/README.md)

---

## Hardware Context

The robot description represents a differential-drive AMR platform with:

- Two powered drive wheels.
- Caster wheel assembly.
- 2D LiDAR.
- IMU.
- Raspberry Pi-based computing architecture in the physical platform.

Simulation behavior and physical hardware performance must be validated separately.

---

## Development

The project is organized to support independent development of its ROS 2 packages.

Build artifacts and local environment files are excluded through `.gitignore`.

---

## License

No open-source license has been selected yet. Until a license is added, this project remains all-rights-reserved.

---

## Author

**Hamam Elhassin**

[GitHub Profile](https://github.com/enghamam01-mec)

<div align="center">

**Astra AMR — Building Autonomous Mobile Robotics with ROS 2**

</div>
