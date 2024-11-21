from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    declare_host_destination_arg = DeclareLaunchArgument(
        "host_destination",
        description="IP address of this pc, put the same on xsense",
    )
    host_destination = LaunchConfiguration("host_destination")

    declare_bag_name_arg = DeclareLaunchArgument(
        "bag_name", description="Name of the bag file"
    )
    bag_name = LaunchConfiguration("bag_name")
    return LaunchDescription(
        [
            declare_host_destination_arg,
            declare_bag_name_arg,
            Node(
                package="xsens_mvn_driver",
                executable="xsens_mvn_driver",
                name="xsens_mvn_driver",
                namespace="xsens/mvn",
                output="screen",
                emulate_tty=True,
                parameters=[
                    {"port": 9763},
                    {"host_destination": host_destination},
                    {"frame_id_string": "world"},
                    {"publish_angular_segment_kinematics": True},
                    {"publish_center_of_mass": True},
                    {"publish_character_metadata": True},
                    {"publish_joint_angles": True},
                    {"publish_linear_segment_kinematics": True},
                    {"publish_tracker_kinematics": True},
                    {"publish_virtual_marker_set": True},
                    {"topic_angular_segment_kinematics": "angular_segment_kinematics"},
                    {"topic_center_of_mass": "center_of_mass"},
                    {"topic_character_metadata": "character_metadata"},
                    {"topic_joint_angles": "joint_angles"},
                    {"topic_linear_segment_kinematics": "linear_segment_kinematics"},
                    {"topic_tracker_kinematics": "tracker_kinematics"},
                    {"topic_virtual_marker_set": "virtual_marker_set"},
                ],
            ),
            ExecuteProcess(
                cmd=["ros2", "bag", "record", "-o", bag_name, "-a"],
                output="screen",
            ),
        ]
    )
