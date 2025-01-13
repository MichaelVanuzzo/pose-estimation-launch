from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import LaunchConfiguration
import os
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    declare_bag_name_arg = DeclareLaunchArgument("bag_name", description="Name of the bag that needs to be played")
    bag_name = LaunchConfiguration("bag_name")

    joints_cfg = os.path.join(
        get_package_share_directory("hiros_mvn_converter"),
        "config",
        "joints_config.yaml",
    )

    links_cfg = os.path.join(
        get_package_share_directory("hiros_mvn_converter"),
        "config",
        "links_config.yaml",
    )

    return LaunchDescription(
        [
            declare_bag_name_arg,
            Node(
                package="hiros_mvn_converter",
                executable="hiros_mvn_converter",
                name="mvn_converter",
                namespace="suit",
                output="screen",
                parameters=[
                    {"input_linear_segment_kinematics_topic": "/xsens/mvn/linear_segment_kinematics"},
                    {"input_tracker_kinematics_topic": "/xsens/mvn/tracker_kinematics"},
                    {"output_topic": "skeleton_group"},
                    {"use_linear_segment_kinematics": True},
                    {"use_tracker_kinematics": True},
                    {"publish_skeleton": True},
                    {"publish_tfs": True},
                    {"publish_in_global_reference_frame": False},
                    {"global_reference_frame": '""'},
                    {"override_skeleton_frame": False},
                    {"new_frame": '""'},
                    {"skeleton_id": -1},
                    joints_cfg,
                    links_cfg,
                ],
            ),
            Node(
                package="hiros_skeleton_publisher",
                executable="hiros_skeleton_publisher",
                name="skeleton_publisher",
                namespace="suit",
                output="screen",
                parameters=[
                    {"input_topic": "skeleton_group"},
                    {"output_topic": "skeleton"},
                    {"criterion": "min_id"},
                    {"id": -1},
                    {"frame": '""'},
                    {"idx": -1},
                    {
                        "ids": [
                            -1,
                        ]
                    },
                    {"publish_tfs": False},
                    {"skeleton_id": -1},
                ],
            ),
            Node(
                package="hiros_skeleton_visualizer",
                executable="hiros_skeleton_visualizer",
                name="skeleton_visualizer",
                namespace="suit",
                output="screen",
                emulate_tty=True,
                parameters=[
                    {"input_topic": "/skeleton"},
                    {"output_topic": "/visualize"},
                    {"publish_tfs": False},
                    {"seed": 0},
                    {"lifetime": 0.1},
                    {"alpha": 1.0},
                ],
            ),
            ExecuteProcess(
                cmd=["ros2", "bag", "play", bag_name],
                output="screen",
            ),
        ]
    )
