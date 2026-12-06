"""Launch Nav2 against the live map produced by SLAM Toolbox."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from nav2_common.launch import RewrittenYaml


def generate_launch_description():
    """Create the lifecycle-managed Nav2 navigation launch."""
    nav2_share = get_package_share_directory('nav2_bringup')
    default_params = os.path.join(nav2_share, 'params', 'nav2_params.yaml')

    # The Nav2 example values are intentionally generic.  In particular, its
    # 0.5 m progress requirement makes this compact rover abort while turning,
    # and its 0.7 m inflation radius leaves little traversable space here.
    configured_params = RewrittenYaml(
        source_file=LaunchConfiguration('params_file'),
        param_rewrites={
            'bt_navigator.ros__parameters.robot_base_frame':
                'base_footprint',
            'controller_server.ros__parameters.failure_tolerance': '1.0',
            'controller_server.ros__parameters.controller_frequency': '10.0',
            'controller_server.ros__parameters.progress_checker.'
            'required_movement_radius': '0.10',
            'controller_server.ros__parameters.progress_checker.'
            'movement_time_allowance': '20.0',
            'controller_server.ros__parameters.general_goal_checker.'
            'xy_goal_tolerance': '0.15',
            'controller_server.ros__parameters.FollowPath.time_steps': '40',
            'controller_server.ros__parameters.FollowPath.model_dt': '0.1',
            'controller_server.ros__parameters.FollowPath.batch_size': '800',
            'controller_server.ros__parameters.FollowPath.vx_max': '0.5',
            'controller_server.ros__parameters.FollowPath.vx_min': '-0.25',
            'controller_server.ros__parameters.FollowPath.wz_max': '1.5',
            'controller_server.ros__parameters.FollowPath.visualize': 'false',
            'controller_server.ros__parameters.FollowPath.CostCritic.'
            'consider_footprint': 'true',
            'local_costmap.local_costmap.ros__parameters.robot_base_frame':
                'base_footprint',
            'local_costmap.local_costmap.ros__parameters.footprint':
                '[[-0.29, -0.22], [-0.29, 0.22], '
                '[0.29, 0.22], [0.29, -0.22]]',
            'local_costmap.local_costmap.ros__parameters.inflation_layer.'
            'inflation_radius': '0.45',
            'local_costmap.local_costmap.ros__parameters.inflation_layer.'
            'cost_scaling_factor': '5.0',
            'global_costmap.global_costmap.ros__parameters.robot_base_frame':
                'base_footprint',
            'global_costmap.global_costmap.ros__parameters.footprint':
                '[[-0.29, -0.22], [-0.29, 0.22], '
                '[0.29, 0.22], [0.29, -0.22]]',
            'global_costmap.global_costmap.ros__parameters.inflation_layer.'
            'inflation_radius': '0.45',
            'global_costmap.global_costmap.ros__parameters.inflation_layer.'
            'cost_scaling_factor': '5.0',
            'behavior_server.ros__parameters.robot_base_frame':
                'base_footprint',
            'collision_monitor.ros__parameters.FootprintApproach.'
            'time_before_collision': '0.8',
        },
        convert_types=True,
    )

    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        DeclareLaunchArgument(
            'params_file',
            default_value=default_params,
            description='Base Nav2 parameter file to apply rover tuning to.',
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(nav2_share, 'launch', 'navigation_launch.py')
            ),
            launch_arguments={
                'use_sim_time': LaunchConfiguration('use_sim_time'),
                'autostart': 'true',
                'use_composition': 'False',
                'params_file': configured_params,
            }.items(),
        ),
    ])
