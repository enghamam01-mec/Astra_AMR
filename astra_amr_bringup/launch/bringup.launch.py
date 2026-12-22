#!/usr/bin/env python3

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
import os


def generate_launch_description():
    gazebo_share = get_package_share_directory('astra_amr_gazebo')
    navigation_share = get_package_share_directory('astra_amr_navigation')

    gazebo_launch = os.path.join(gazebo_share, 'launch', 'gazebo.launch.py')
    navigation_launch = os.path.join(navigation_share, 'launch', 'navigation.launch.py')

    world = LaunchConfiguration('world')
    floor = LaunchConfiguration('floor')
    map_file = LaunchConfiguration('map')

    spawn_args = {
        'world': world,
        'floor': floor,
        'x': LaunchConfiguration('x'),
        'y': LaunchConfiguration('y'),
        'z': LaunchConfiguration('z'),
        'yaw': LaunchConfiguration('yaw'),
    }

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(gazebo_launch),
        launch_arguments=spawn_args.items(),
    )

    navigation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(navigation_launch),
        launch_arguments={
            'world': world,
            'floor': floor,
            'map': map_file,
        }.items(),
    )

    return LaunchDescription([
        DeclareLaunchArgument('world', default_value='astra_indoor_world'),
        DeclareLaunchArgument('floor', default_value='0'),
        DeclareLaunchArgument('map', default_value=''),
        DeclareLaunchArgument('x', default_value=''),
        DeclareLaunchArgument('y', default_value=''),
        DeclareLaunchArgument('z', default_value=''),
        DeclareLaunchArgument('yaw', default_value=''),
        gazebo,
        navigation,
    ])
