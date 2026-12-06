"""Launch the lifecycle-managed asynchronous SLAM Toolbox node."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    """Create an automatically configured and activated SLAM launch."""
    params_file = os.path.join(
        get_package_share_directory('rover_sim'),
        'config',
        'slam_params.yaml',
    )
    slam_launch = os.path.join(
        get_package_share_directory('slam_toolbox'),
        'launch',
        'online_async_launch.py',
    )

    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(slam_launch),
            launch_arguments={
                'autostart': 'true',
                'use_lifecycle_manager': 'false',
                'use_sim_time': LaunchConfiguration('use_sim_time'),
                'slam_params_file': params_file,
            }.items(),
        ),
    ])
