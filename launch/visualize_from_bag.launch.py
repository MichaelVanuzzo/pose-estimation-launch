from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import LaunchConfiguration
import os
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    declare_bag_name_arg = DeclareLaunchArgument(
        "bag_name", description="Name of the bag that needs to be played"
    )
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
                output="screen",
                parameters=[
                    {
                        "input_linear_segment_kinematics_topic": "/xsens/mvn/linear_segment_kinematics"
                    },
                    {"input_tracker_kinematics_topic": "/xsens/mvn/tracker_kinematics"},
                    {"output_topic": "/skeleton"},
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
            ExecuteProcess(
                cmd=["ros2", "bag", "play", bag_name],
                output="screen",
            ),
        ]
    )
