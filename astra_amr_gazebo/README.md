# Astra AMR Gazebo

Gazebo Fortress simulation resources for Astra AMR.

## Contents

- `worlds/`: indoor, factory, and multi-floor company SDF worlds.
- `launch/gazebo.launch.py`: launches Gazebo, robot description, bridges, ros2_control spawners, and RViz2.
- `tools/`: deterministic world/map generation scripts and geometry helpers.
- `docs/`: plan-view previews for generated environments.

## Launch

```bash
ros2 launch astra_amr_gazebo gazebo.launch.py world:=astra_indoor_world
ros2 launch astra_amr_gazebo gazebo.launch.py world:=astra_factory
ros2 launch astra_amr_gazebo gazebo.launch.py world:=astra_company floor:=1
```

Spawn overrides are available through `x`, `y`, `z`, and `yaw` launch arguments.

The launcher obtains Xacro, controller YAML, and RViz resources from `astra_amr_description`; world files come from this package.

## Regenerate factory/company worlds and maps

From the repository root:

```bash
python3 astra_amr_gazebo/tools/generate_worlds.py
```

The generator writes SDF files here and corresponding map YAML/PGM files into `astra_amr_navigation/maps`. Python dependencies: NumPy, SciPy, and Pillow.
