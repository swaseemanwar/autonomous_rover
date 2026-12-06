"""Launch the complete autonomous rover simulation stack."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def _include(package, launch_file, condition=None):
    """Include a launch file and forward the shared simulation clock option."""
    return IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory(package),
                'launch',
                launch_file,
            )
        ),
        condition=condition,
        launch_arguments={
            'use_sim_time': LaunchConfiguration('use_sim_time'),
        }.items(),
    )


def generate_launch_description():
    """Start simulation, mapping, navigation, vision, and visualization."""
    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        DeclareLaunchArgument(
            'slam',
            default_value='true',
            description='Start SLAM Toolbox.',
        ),
        DeclareLaunchArgument(
            'vision',
            default_value='false',
            description='Start colour object detection (additional CPU load).',
        ),
        DeclareLaunchArgument(
            'gazebo_gui',
            default_value='false',
            description='Open Gazebo graphics in addition to RViz.',
        ),
        DeclareLaunchArgument(
            'navigation',
            default_value='true',
            description='Start the Nav2 navigation stack.',
        ),
        DeclareLaunchArgument(
            'rviz',
            default_value='true',
            description='Start RViz with the Nav2 visualization.',
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    get_package_share_directory('rover_sim'),
                    'launch',
                    'gazebo_rover.launch.py',
                )
            ),
            launch_arguments={
                'use_sim_time': LaunchConfiguration('use_sim_time'),
                'gazebo_gui': LaunchConfiguration('gazebo_gui'),
            }.items(),
        ),
        _include(
            'rover_sim',
            'slam.launch.py',
            IfCondition(LaunchConfiguration('slam')),
        ),
        _include(
            'rov_vision',
            'object_detection.launch.py',
            IfCondition(LaunchConfiguration('vision')),
        ),
        _include(
            'rover_sim',
            'navigation.launch.py',
            IfCondition(LaunchConfiguration('navigation')),
        ),
        _include(
            'nav2_bringup',
            'rviz_launch.py',
            IfCondition(LaunchConfiguration('rviz')),
        ),
    ])
