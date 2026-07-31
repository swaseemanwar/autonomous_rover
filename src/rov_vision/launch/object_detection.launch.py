from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    """
    Launch the object detection node.
    Run alongside the main sim:
        Terminal 1: ros2 launch rover_description gazebo_rover.launch.py
        Terminal 2: ros2 launch rov_vision object_detection.launch.py
    """

    detector = Node(
        package='rov_vision',
        executable='object_detector',
        name='object_detector',
        output='screen',
        parameters=[{'use_sim_time': True}],
    )

    return LaunchDescription([detector])
