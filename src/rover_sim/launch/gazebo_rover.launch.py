"""Launch the rover in Gazebo Harmonic with its ROS 2 bridges."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    ExecuteProcess,
    IncludeLaunchDescription,
    TimerAction,
)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
import xacro


def generate_launch_description():
    """Create the Gazebo simulation launch description."""
    package_share = get_package_share_directory('rover_sim')
    xacro_file = os.path.join(package_share, 'urdf', 'rover.xacro')
    world_file = os.path.join(package_share, 'worlds', 'rover_simple_world.sdf')
    robot_description = xacro.process_file(xacro_file).toxml()
    use_sim_time = LaunchConfiguration('use_sim_time')

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('ros_gz_sim'),
                'launch',
                'gz_sim.launch.py',
            )
        ),
        launch_arguments={
            # Run the simulation server without the costly Gazebo 3-D client.
            # RViz remains available for mapping and navigation visualization.
            'gz_args': ['-r -s -v 2 ', world_file],
            'on_exit_shutdown': 'true',
        }.items(),
    )

    gazebo_gui = ExecuteProcess(
        cmd=['gz', 'sim', '-g', '-v', '2', '--force-version', '8'],
        condition=IfCondition(LaunchConfiguration('gazebo_gui')),
        output='screen',
    )

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': use_sim_time,
        }],
    )

    # Give Gazebo time to advertise its create service. The create executable
    # then waits for robot_description, which is transient-local from RSP.
    spawn_rover = TimerAction(
        period=2.0,
        actions=[Node(
            package='ros_gz_sim',
            executable='create',
            name='spawn_rover',
            output='screen',
            arguments=[
                '-name', 'rover',
                '-topic', 'robot_description',
                '-x', '0.0',
                '-y', '0.0',
                '-z', '0.11',
            ],
        )],
    )

    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='rover_bridge',
        output='screen',
        arguments=[
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
            '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
            '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
            '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model',
            '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan',
            '/camera/image_raw@sensor_msgs/msg/Image[gz.msgs.Image',
            '/camera/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo',
        ],
        parameters=[{'use_sim_time': use_sim_time}],
    )

    # Gazebo supplies wheel odometry and robot_localization supplies the one
    # authoritative odom -> base_footprint transform.
    ekf = Node(
        package='robot_localization',
        executable='ekf_node',
        name='ekf_filter_node',
        output='screen',
        parameters=[os.path.join(package_share, 'config', 'ekf.yaml'), {
            'use_sim_time': use_sim_time,
        }],
        remappings=[('odometry/filtered', 'odom/filtered')],
    )

    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        DeclareLaunchArgument(
            'gazebo_gui',
            default_value='false',
            description='Open the Gazebo 3-D client (costs simulation speed).',
        ),
        gazebo,
        gazebo_gui,
        robot_state_publisher,
        bridge,
        ekf,
        spawn_rover,
    ])
