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
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')

    default_params_file = os.path.join(amr_description_dir, 'config', 'nav2_params.yaml')
    default_rviz_config = os.path.join(amr_description_dir, 'config', 'navigation.rviz')

    return LaunchDescription([
        DeclareLaunchArgument(
            'map',
            description='Full path to the map yaml file to use for localization '
                         '(required, e.g. map:=/home/mic-732/ros2_ws/maps/test_map.yaml)'
        ),
        DeclareLaunchArgument(
            'params_file',
            default_value=default_params_file,
            description='Full path to the nav2 parameters file'
        ),
        DeclareLaunchArgument(
            'use_composition',
            default_value='False',
            description='Whether to run nav2 nodes composed in a single container. '
                         'Keep False: amcl has intermittently failed to load when True.'
        ),
        DeclareLaunchArgument(
            'rviz',
            default_value='true',
            description='Whether to start RViz with the saved navigation layout'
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
                os.path.join(amr_description_dir, 'launch', 'slam_helper.launch.py')
            ),
        ),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(nav2_bringup_dir, 'launch', 'bringup_launch.py')
            ),
            launch_arguments={
                'use_sim_time': 'false',
                'use_composition': LaunchConfiguration('use_composition'),
                'map': LaunchConfiguration('map'),
                'params_file': LaunchConfiguration('params_file'),
            }.items()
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
