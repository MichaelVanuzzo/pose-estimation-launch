import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch.conditions import IfCondition

import yaml


def generate_launch_description():
    ld = LaunchDescription()

    weight = 0.98

    declare_host_ip_arg = DeclareLaunchArgument("host_ip", description="IP address of this pc, put the same on xsense")
    ld.add_action(declare_host_ip_arg)
    host_ip = LaunchConfiguration("host_ip")

    declare_visualize_arg = DeclareLaunchArgument("visualize", default_value="true", description="Enable visualization", choices=["true", "false"])
    ld.add_action(declare_visualize_arg)
    visualize = LaunchConfiguration("visualize")

    declare_suit_number_arg = DeclareLaunchArgument("suit_number", default_value="0", description="Suit number for xsens MVN")
    declare_mvn_skeleton_id_arg = DeclareLaunchArgument("mvn_skeleton_id", default_value="10", description="Skeleton ID for the converter")
    declare_body_number_arg = DeclareLaunchArgument("body_number", default_value="0", description="Body number for skeleton tracking")
    declare_k4a_skeleton_id_arg = DeclareLaunchArgument("k4a_skeleton_id", default_value="20", description="ID for the skeleton")

    ld.add_action(declare_suit_number_arg)
    ld.add_action(declare_mvn_skeleton_id_arg)
    ld.add_action(declare_body_number_arg)
    ld.add_action(declare_k4a_skeleton_id_arg)

    suit_number = LaunchConfiguration("suit_number")
    mvn_skeleton_id = LaunchConfiguration("mvn_skeleton_id")
    body_number = LaunchConfiguration("body_number")
    k4a_skeleton_id = LaunchConfiguration("k4a_skeleton_id")

    # Read camera name from configuration file
    camera_name_config = os.path.join(get_package_share_directory("pose_estimation_launch"), "config", "camera_names.yaml")
    with open(camera_name_config, "r") as file:
        camera_name = yaml.safe_load(file)["camera_name"]

    marker_ids_cfg = os.path.join(get_package_share_directory("pose_estimation_launch"), "config", "marker_ids.yaml")

    # Aligner
    skeleton_aligner = Node(
        package="skeleton_aligner",
        executable="skeleton_aligner",
        name="skeleton_aligner",
        namespace="pose_estimation",
        output="screen",
        emulate_tty=True,
        parameters=[
            {"input_topics": [[camera_name, "/body", body_number, "/skeleton"], ["xsens/mvn/suit", suit_number, "/skeleton"]]},
            {"weight": weight},
            marker_ids_cfg,
        ],
    )

    mvn_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(get_package_share_directory("pose_estimation_launch"), "launch", "mvn_pose_estimation.launch.py")),
        launch_arguments={"suit_number": suit_number, "skeleton_id": mvn_skeleton_id, "host_ip": host_ip}.items(),
    )

    k4a_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(get_package_share_directory("pose_estimation_launch"), "launch", "k4a_pose_estimation.launch.py")),
        launch_arguments={"body_number": body_number, "skeleton_id": k4a_skeleton_id}.items(),
    )

    # Skeleton Visualizers (only when visualize is true)
    skeleton_visualizer_mvn = Node(
        package="hiros_skeleton_visualizer",
        executable="hiros_skeleton_visualizer",
        name="skeleton_visualizer_xsens",
        namespace="pose_estimation",
        output="screen",
        emulate_tty=True,
        parameters=[
            {"input_topic": ["xsens/mvn/suit", suit_number, "/skeleton"]},
            {"output_topic": ["xsens/mvn/suit", suit_number, "/skeleton/markers"]},
            {"publish_tfs": False},
            {"seed": 0},
            {"lifetime": 1.0},
            {"alpha": 1.0},
        ],
        condition=IfCondition(visualize),
    )
    skeleton_visualizer_k4a = Node(
        package="hiros_skeleton_visualizer",
        executable="hiros_skeleton_visualizer",
        name="skeleton_visualizer_kinect",
        namespace="pose_estimation",
        output="screen",
        emulate_tty=True,
        parameters=[
            {"input_topic": [camera_name, "/body", body_number, "/skeleton"]},
            {"output_topic": [camera_name, "/body", body_number, "/skeleton/markers"]},
            {"publish_tfs": False},
            {"seed": 0},
            {"lifetime": 1.0},
            {"alpha": 0.8},
        ],
        condition=IfCondition(visualize),
    )

    ld.add_action(mvn_launch)
    ld.add_action(k4a_launch)
    ld.add_action(skeleton_aligner)
    ld.add_action(skeleton_visualizer_mvn)
    ld.add_action(skeleton_visualizer_k4a)

    return ld
