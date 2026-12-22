#!/usr/bin/env python3

import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    OpaqueFunction,
    TimerAction,
)

from launch.launch_description_sources import PythonLaunchDescriptionSource

from launch.substitutions import LaunchConfiguration

from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            'map', default_value='',
            description='Full path to a map yaml. If empty, the map shipped for '
                        '`world` (and `floor`) is used.'),
        DeclareLaunchArgument(
            'world', default_value='astra_indoor_world',
            description='astra_indoor_world | astra_factory | astra_company'),
        DeclareLaunchArgument(
            'floor', default_value='0',
            description='Floor for astra_company maps (0, 1, 2)'),
        OpaqueFunction(function=launch_setup),
    ])


def resolve_map(navigation_share, world, floor, user_map):
    if user_map:
        return user_map
    name = world
    if world == 'astra_company' and floor in ('1', '2'):
        name = f'astra_company_floor{floor}'
    shipped = os.path.join(navigation_share, 'maps', name + '.yaml')
    if os.path.exists(shipped):
        return shipped
    raise FileNotFoundError(
        f'No packaged map is available for world={world!r}, floor={floor!r}. '
        'Pass map:=/absolute/path/to/your_map.yaml. '
        'Packaged maps are available for astra_factory and astra_company floors 0, 1, and 2.'
    )


def launch_setup(context, *args, **kwargs):

    # Package directories
    navigation_share = get_package_share_directory(
        'astra_amr_navigation'
    )

    sensor_share = get_package_share_directory(
        'astra_sensor_processing'
    )

    nav2_share = get_package_share_directory(
        'nav2_bringup'
    )

    map_file = resolve_map(
        navigation_share,
        LaunchConfiguration('world').perform(context),
        LaunchConfiguration('floor').perform(context),
        LaunchConfiguration('map').perform(context),
    )

    if not os.path.isfile(map_file):
        raise FileNotFoundError(f'Map YAML does not exist: {map_file}')

    # Astra Nav2 parameters
    nav2_params = os.path.join(
        navigation_share,
        'config',
        'nav2_params.yaml'
    )

    # Existing EKF launch
    ekf_launch_file = os.path.join(
        sensor_share,
        'launch',
        'ekf.launch.py'
    )

    # Official Nav2 bringup
    nav2_launch_file = os.path.join(
        nav2_share,
        'launch',
        'bringup_launch.py'
    )

    # IMU covariance processing node
    imu_covariance_node = Node(
        package='astra_sensor_processing',
        executable='imu_covariance_node',
        name='imu_covariance_node',
        output='screen'
    )

    # EKF
    ekf_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(ekf_launch_file)
    )

    # AMCL + Map Server + Nav2
    nav2_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(nav2_launch_file),

        launch_arguments={
            'map': map_file,
            'use_sim_time': 'True',
            'params_file': nav2_params,
            'autostart': 'True',
            'use_composition': 'False',
        }.items()
    )

    return [

        imu_covariance_node,

        # Allow the IMU processing node to start first.
        TimerAction(
            period=2.0,
            actions=[ekf_launch]
        ),

        # Start localization and navigation.
        TimerAction(
            period=5.0,
            actions=[nav2_launch]
        ),

    ]
