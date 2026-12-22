#!/usr/bin/env python3

import os

import xacro

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    OpaqueFunction,
    RegisterEventHandler,
    TimerAction,
)

from launch.event_handlers import OnProcessExit

from launch.launch_description_sources import PythonLaunchDescriptionSource

from launch.substitutions import LaunchConfiguration

from launch_ros.actions import Node


# Default spawn pose (x, y, z, yaw) per world. z is the floor height + 1 cm.
WORLD_SPAWNS = {
    'astra_indoor_world': (0.0, 0.0, 0.01, 0.0),
    'astra_factory':      (-10.0, 7.0, 0.01, 0.0),
    # astra_company has 3 floors; pick one with floor:=0|1|2
    'astra_company':      (0.0, -11.0, 0.01, 0.0),
}
COMPANY_FLOORS = {
    '0': (0.0, -11.0, 0.01, 0.0),
    '1': (6.2, 3.0, 3.61, 0.0),
    '2': (-6.2, 3.0, 7.21, 0.0),
}


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            'world', default_value='astra_indoor_world',
            description='World name = file in worlds/ without .sdf '
                        '(astra_indoor_world | astra_factory | astra_company)'),
        DeclareLaunchArgument(
            'floor', default_value='0',
            description='Spawn floor for astra_company (0, 1 or 2)'),
        DeclareLaunchArgument('x', default_value='', description='Spawn x override'),
        DeclareLaunchArgument('y', default_value='', description='Spawn y override'),
        DeclareLaunchArgument('z', default_value='', description='Spawn z override'),
        DeclareLaunchArgument('yaw', default_value='', description='Spawn yaw override [rad]'),
        OpaqueFunction(function=launch_setup),
    ])


def launch_setup(context, *args, **kwargs):

    world_name = LaunchConfiguration('world').perform(context)
    floor = LaunchConfiguration('floor').perform(context)

    spawn = WORLD_SPAWNS.get(world_name, (0.0, 0.0, 0.01, 0.0))
    if world_name == 'astra_company':
        spawn = COMPANY_FLOORS.get(floor, spawn)
    spawn = list(spawn)
    for k, name in enumerate(['x', 'y', 'z', 'yaw']):
        override = LaunchConfiguration(name).perform(context)
        if override != '':
            spawn[k] = float(override)

    # =====================================================
    # Package paths
    # =====================================================

    description_share = get_package_share_directory('astra_amr_description')
    gazebo_share = get_package_share_directory('astra_amr_gazebo')

    ros_gz_sim_share = get_package_share_directory('ros_gz_sim')

    xacro_file = os.path.join(
        description_share,
        'urdf',
        'robot.urdf.xacro'
    )

    world_file = os.path.join(
        gazebo_share,
        'worlds',
        world_name + '.sdf'
    )

    # astra_nav2.rviz was referenced here but never existed in the package.
    rviz_config_file = os.path.join(description_share, 'rviz', 'astra_nav2.rviz')
    if not os.path.exists(rviz_config_file):
        rviz_config_file = os.path.join(description_share, 'rviz', 'astra_amr.rviz')

    controllers_file = os.path.join(
        description_share,
        'config',
        'controllers.yaml'
    )

    gazebo_launch_file = os.path.join(
        ros_gz_sim_share,
        'launch',
        'gz_sim.launch.py'
    )

    for required_path in (xacro_file, world_file, controllers_file, rviz_config_file):
        if not os.path.isfile(required_path):
            raise FileNotFoundError(f'Required Astra simulation resource not found: {required_path}')


    # =====================================================
    # Robot Description
    # =====================================================

    robot_description_xml = xacro.process_file(xacro_file).toxml()

    robot_description = {
        'robot_description': robot_description_xml
    }


    # =====================================================
    # Robot State Publisher
    # =====================================================

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[
            robot_description,
            {'use_sim_time': True}
        ],
    )


    # =====================================================
    # Gazebo Fortress
    # =====================================================

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(gazebo_launch_file),

        launch_arguments={
            'gz_args': f'-r -v 3 {world_file}'
        }.items(),
    )


    # =====================================================
    # Clock Bridge
    # =====================================================

    clock_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='clock_bridge',
        output='screen',
        arguments=[
            '/clock@rosgraph_msgs/msg/Clock[ignition.msgs.Clock'
        ],
    )


    # =====================================================
    # LiDAR Bridge
    # =====================================================

    lidar_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='lidar_bridge',
        output='screen',

        arguments=[
            '/scan@sensor_msgs/msg/LaserScan[ignition.msgs.LaserScan',
        ],

        parameters=[
            {'override_frame_id': 'lidar_link'}
        ],
    )


    # =====================================================
    # IMU Bridge
    # =====================================================

    imu_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='imu_bridge',
        output='screen',

        arguments=[
            '/imu@sensor_msgs/msg/Imu[ignition.msgs.IMU'
        ],

        parameters=[
            {'override_frame_id': 'imu_link'}
        ],
    )


    # =====================================================
    # Spawn Astra AMR
    # =====================================================

    spawn_robot = Node(
        package='ros_gz_sim',
        executable='create',
        name='spawn_astra_amr',
        output='screen',

        arguments=[
            '-world', world_name,
            '-topic', 'robot_description',
            '-name', 'astra_amr',
            '-x', str(spawn[0]),
            '-y', str(spawn[1]),
            '-z', str(spawn[2]),
            '-Y', str(spawn[3]),
        ],
    )


    # =====================================================
    # Joint State Broadcaster Spawner
    # =====================================================

    joint_state_broadcaster_spawner = Node(
        package='controller_manager',
        executable='spawner',
        name='joint_state_broadcaster_spawner',
        output='screen',

        arguments=[
            'joint_state_broadcaster',

            '--controller-manager',
            '/controller_manager',

            '--controller-manager-timeout',
            '120',
        ],
    )


    # =====================================================
    # Differential Drive Controller Spawner
    # =====================================================

    diff_drive_controller_spawner = Node(
        package='controller_manager',
        executable='spawner',
        name='diff_drive_controller_spawner',
        output='screen',

        arguments=[
            'diff_drive_controller',

            '--controller-manager',
            '/controller_manager',

            '--param-file',
            controllers_file,

            '--controller-manager-timeout',
            '120',
        ],
    )


    # =====================================================
    # RViz
    # =====================================================

    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',

        arguments=[
            '-d',
            rviz_config_file
        ],

        parameters=[
            {'use_sim_time': True}
        ],
    )


    # =====================================================
    # Launch Description
    # =====================================================

    return [

        gazebo,

        robot_state_publisher,

        clock_bridge,

        lidar_bridge,

        imu_bridge,


        # Spawn robot after Gazebo initialization.
        TimerAction(
            period=5.0,
            actions=[spawn_robot]
        ),


        # Start Joint State Broadcaster after spawning.
        RegisterEventHandler(
            OnProcessExit(
                target_action=spawn_robot,
                on_exit=[
                    joint_state_broadcaster_spawner,
                ]
            )
        ),


        # Start Differential Drive after Joint State Broadcaster.
        RegisterEventHandler(
            OnProcessExit(
                target_action=joint_state_broadcaster_spawner,
                on_exit=[
                    diff_drive_controller_spawner,
                    TimerAction(
                        period=5.0,
                        actions=[rviz]
                    )
                ]
            )
        ),

    ]