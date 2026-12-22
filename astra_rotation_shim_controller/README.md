# Astra Rotation Shim Controller

A custom Nav2 controller plugin derived from `nav2_rotation_shim_controller::RotationShimController`.

During the Rotation Shim alignment phase, it can add a configurable forward creep velocity. Before adding that linear component, it predicts the combined differential-drive arc and checks the robot footprint against the local costmap. If the predicted arc is not safe, it preserves the original in-place rotation command.

## Parameters

| Parameter | Default | Meaning |
|---|---:|---|
| `translation_speed` | `0.03` m/s | Forward speed added during initial alignment, when the simulated arc is safe. |
| `max_cost_threshold` | `254.0` | Cost threshold used to reject the predicted footprint trajectory. |

The implementation in this repository caps `translation_speed` at `0.3` m/s. A change to this controller must be rebuilt and retested with the robot stationary first, then in an open area.

## Plugin class

`astra_rotation_shim_controller::AstraRotationShimController`

The plugin is exported for `nav2_core::Controller` through `astra_rotation_shim_controller.xml`.
