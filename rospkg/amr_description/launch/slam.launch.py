import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    amr_description_dir = get_package_share_directory('amr_description')
    default_params_file = os.path.join(amr_description_dir, 'config', 'slam_toolbox_params.yaml')
    default_rviz_config = os.path.join(amr_description_dir, 'config', 'slam.rviz')

    return LaunchDescription([
        DeclareLaunchArgument(
            'slam_params_file',
            default_value=default_params_file,
            description='Full path to the slam_toolbox parameters file'
        ),
        DeclareLaunchArgument(
            'rviz',
            default_value='true',
            description='Whether to start RViz with the saved slam layout'
        ),
        DeclareLaunchArgument(
            'rviz_config',
            default_value=default_rviz_config,
            description='Full path to the RViz config file to load'
        ),

        # Provides /merged/scan (dual_laser_merger) and odom -> base_link TF (odom_broadcaster).
        # Requires bringup.launch.py to already be running (robot_state_publisher, lidar drivers).
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    get_package_share_directory('amr_description'), 'launch', 'slam_helper.launch.py')
            ),
        ),

        Node(
            package='slam_toolbox',
            executable='async_slam_toolbox_node',
            name='slam_toolbox',
            output='screen',
            parameters=[LaunchConfiguration('slam_params_file')],
        ),

        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', LaunchConfiguration('rviz_config')],
            output='screen',
            condition=IfCondition(LaunchConfiguration('rviz')),
        ),
    ])
