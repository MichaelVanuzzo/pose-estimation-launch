from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import LaunchConfiguration
import os
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():

    declare_suit_number_arg = DeclareLaunchArgument("suit_number", default_value="0", description="Suit number for xsens MVN")
    declare_skeleton_id_arg = DeclareLaunchArgument("skeleton_id", default_value="10", description="Skeleton ID for the converter")
    declare_bag_name_arg = DeclareLaunchArgument("bag_name", description="Name of the bag that needs to be played")

    suit_number = LaunchConfiguration("suit_number")
    skeleton_id = LaunchConfiguration("skeleton_id")
    bag_name = LaunchConfiguration("bag_name")

    joints_cfg = os.path.join(get_package_share_directory("hiros_mvn_converter"), "config", "joints_config.yaml")
    links_cfg = os.path.join(get_package_share_directory("hiros_mvn_converter"), "config", "links_config.yaml")

    return LaunchDescription(
        [
            declare_suit_number_arg,
            declare_skeleton_id_arg,
            declare_bag_name_arg,
            Node(
                package="hiros_mvn_converter",
                executable="hiros_mvn_converter",
                name="mvn_converter",
                namespace="pose_estimation",
                output="screen",
                parameters=[
                    {"angular_segment_kinematics_topic": ["/xsens/mvn/suit", suit_number, "/angular_segment_kinematics"]},
                    {"linear_segment_kinematics_topic": ["/xsens/mvn/suit", suit_number, "/linear_segment_kinematics"]},
                    {"output_topic": ["xsens/mvn/suit", suit_number, "/skeleton"]},
                    {"publish_skeleton": True},
                    {"publish_tfs": True},
                    {"publish_in_global_reference_frame": False},
                    {"global_reference_frame": '""'},
                    {"override_skeleton_frame": False},
                    {"new_frame": '""'},
                    {"skeleton_id": skeleton_id},
                    joints_cfg,
                    links_cfg,
                ],
            ),
            ExecuteProcess(
                cmd=["ros2", "bag", "play", "--loop", bag_name],
                output="screen",
            ),
        ]
    )
