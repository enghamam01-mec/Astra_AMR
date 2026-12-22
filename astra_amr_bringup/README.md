# Astra AMR Bringup

Convenience launch entry points for launching the complete Astra AMR simulation and navigation workflow.

## Full Simulation and Navigation

The indoor environment is the default world. Launch the complete system using:

```bash
ros2 launch astra_amr_bringup bringup.launch.py
```

The launch file starts the Gazebo simulation, robot, sensor processing, EKF, map server, AMCL, and Nav2.

### Alternative Environments

**Factory environment:**

```bash
ros2 launch astra_amr_bringup bringup.launch.py world:=astra_factory
```

**Company environment (Floor 0):**

```bash
ros2 launch astra_amr_bringup bringup.launch.py world:=astra_company
```

**Company environment (Floor 1):**

```bash
ros2 launch astra_amr_bringup bringup.launch.py world:=astra_company floor:=1
```

**Company environment (Floor 2):**

```bash
ros2 launch astra_amr_bringup bringup.launch.py world:=astra_company floor:=2
```

Each environment has a corresponding map included in the `astra_amr_navigation` package. The appropriate map is selected automatically based on the chosen world and floor.

A custom map can also be provided using the `map` argument:

```bash
ros2 launch astra_amr_bringup bringup.launch.py \
  world:=astra_indoor_world \
  map:=/absolute/path/to/map.yaml
```

## Keyboard Teleoperation

After starting the simulation, open a separate terminal and run:

```bash
ros2 launch astra_amr_bringup teleop.launch.py
```

Use the keyboard to control the robot through the teleoperation node.