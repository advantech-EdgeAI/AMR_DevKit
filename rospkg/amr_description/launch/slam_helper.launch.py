import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import ComposableNodeContainer, Node
from launch_ros.descriptions import ComposableNode
import math

def generate_launch_description():

    dual_laser_merger_node = ComposableNodeContainer(
        name='laser_merger_container',
        namespace='',
        package='rclcpp_components',
        executable='component_container',
        composable_node_descriptions=[
            ComposableNode(
                package='dual_laser_merger',
                plugin='merger_node::MergerNode',
                name='dual_laser_merger',
                parameters=[
                    {'laser_1_topic': '/front_right_corner/scan'},
                    {'laser_2_topic': '/rear_left_corner/scan'},
                    {'merged_scan_topic': '/merged/scan'},
                    {'target_frame': 'base_link'},
                    # These offsets are applied on TOP of the existing mount_frame -> base_link
                    # TF (which URDF already defines correctly), not in place of it. So they
                    # must only carry the rplidar's internal -90 deg mechanical offset (the
                    # bit missing from the raw scan's header.frame_id, which is the mount frame,
                    # not the actual rplidar sensor frame) — NOT the full mount angle, or the
                    # mount rotation gets counted twice.
                    {'laser_1_x_offset': 0.0},
                    {'laser_1_y_offset': 0.0},
                    {'laser_2_x_offset': 0.0},
                    {'laser_2_y_offset': 0.0},
                    # Blank out the angle range (in each lidar's own frame) that faces the
                    # robot's own IPC enclosure, so it isn't fed into scan matching as a
                    # false obstacle. Values are a first estimate from raw scan short-range
                    # readings; narrow/widen based on how /merged/scan looks.
                    {'laser_1_blank_angle_min': -math.pi / 4},
                    {'laser_1_blank_angle_max': math.pi / 4},
                    {'laser_2_blank_angle_min': -math.pi / 4},
                    {'laser_2_blank_angle_max': math.pi / 4},
                    {'tolerance': 0.1},
                    {'queue_size': 5},
                    {'angle_increment': 0.0019634954084936207},
                    {'scan_time': 0.067},
                    {'range_min': 0.01},
                    {'range_max': 25.0},
                    {'min_height': -1.0},
                    {'max_height': 1.0},
                    {'angle_min': -3.141592654},
                    {'angle_max': 3.141592654},
                    {'inf_epsilon': 1.0},
                    {'use_inf': True},
                    {'allowed_radius': 0.45},
                    {'enable_shadow_filter': True},
                    {'enable_average_filter': True},
                ],
            )
        ],
        output='screen',
    )

    adata_odometry_node = Node(
                package='amr_description',
                executable='odom_broadcaster',
                name='odom_broadcaster',
                output='screen'
    )
    rf2o_laser_odometry_node = Node(
        package='rf2o_laser_odometry',
        executable='rf2o_laser_odometry_node',
        name='rf2o_laser_odometry',
        parameters=[{
            'laser_scan_topic' : '/merged/scan',
            'odom_topic' : '/odom_rf2o',
            'publish_tf' : True,
            'base_frame_id' : 'base_link',
            'odom_frame_id' : 'odom_rf2o',
            'init_pose_from_topic' : '',
            'freq' : 10.0
        }],
    )

    return LaunchDescription([
        dual_laser_merger_node,
        adata_odometry_node
    ])
