# Astra AMR Navigation

Contains the navigation and mapping resources used by Astra AMR, including Nav2 configuration, SLAM Toolbox parameters, environment maps, and navigation launch files.

## Contents

- `config/nav2_params.yaml`: Nav2 parameters for the current navigation configuration.
- `config/mapper_params_online_async.yaml`: SLAM Toolbox parameters.
- `maps/`: packaged map YAML/PGM pairs for the indoor, factory, and company environments.
- `maps/astra_world_session_clean_01.data`: saved SLAM session data.
- `maps/astra_world_session_clean_01.posegraph`: saved SLAM pose graph.
- `launch/navigation.launch.py`: starts IMU covariance processing, EKF, Map Server, AMCL, and Nav2.

## Launch Navigation

The indoor environment is the default. When the robot simulation and its sensor/odometry topics are already running, start navigation with:

```bash
ros2 launch astra_amr_navigation navigation.launch.py
```

The launcher automatically loads:

```text
maps/astra_indoor_world.yaml
```

### Alternative Environments

**Factory environment:**

```bash
ros2 launch astra_amr_navigation navigation.launch.py world:=astra_factory
```

**Company environment (Floor 0):**

```bash
ros2 launch astra_amr_navigation navigation.launch.py world:=astra_company
```

**Company environment (Floor 1):**

```bash
ros2 launch astra_amr_navigation navigation.launch.py world:=astra_company floor:=1
```

**Company environment (Floor 2):**

```bash
ros2 launch astra_amr_navigation navigation.launch.py world:=astra_company floor:=2
```

The launcher automatically selects the corresponding packaged map based on the selected environment and floor.

## Using a Custom Map

A separately generated or saved SLAM map can be provided through the `map` launch argument using its absolute path:

```bash
ros2 launch astra_amr_navigation navigation.launch.py \
  map:=/absolute/path/to/map.yaml
```

When a custom map is specified, it takes priority over the packaged maps.

## Important Notes

- This launch file starts the navigation stack; it does not launch Gazebo or spawn the robot.
- The robot simulation, sensor topics, and odometry must already be running.
- The indoor, factory, and company navigation maps are stored inside this package under `maps/`.
- The saved SLAM session files are retained separately from the occupancy-grid maps used by Nav2 Map Server.
- The Nav2 configuration is maintained in `config/nav2_params.yaml`.