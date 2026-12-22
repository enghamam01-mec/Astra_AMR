#!/usr/bin/env python3

from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    teleop = Node(
        package='teleop_twist_keyboard',
        executable='teleop_twist_keyboard',
        name='astra_teleop_keyboard',
        output='screen',
        remappings=[('cmd_vel', '/cmd_vel')],
    )
    return LaunchDescription([teleop])
