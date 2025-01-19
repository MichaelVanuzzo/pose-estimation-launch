import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import GroupAction, DeclareLaunchArgument
from launch_ros.actions import PushRosNamespace
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import TextSubstitution, LaunchConfiguration
from launch_ros.actions import Node

import yaml


def generate_launch_description():
    ld = LaunchDescription()

    declare_body_number_arg = DeclareLaunchArgument("body_number", default_value="0", description="Body number for skeleton tracking")

    declare_skeleton_id_arg = DeclareLaunchArgument("skeleton_id", default_value="20", description="ID for the skeleton")

    ld.add_action(declare_body_number_arg)
    ld.add_action(declare_skeleton_id_arg)

    body_number = LaunchConfiguration("body_number")
    skeleton_id = LaunchConfiguration("skeleton_id")

    k4a_min_confidence = 0.5
    world_frame_id = "world"

    # Read camera name from configuration file
    camera_name_config = os.path.join(get_package_share_directory("pose_estimation_launch"), "config", "camera_names.yaml")
    with open(camera_name_config, "r") as file:
        camera_name = yaml.safe_load(file)["camera_name"]

    kinect_joints_cfg = os.path.join(get_package_share_directory("hiros_k4abt_converter"), "config", "joints_config.yaml")
    kinect_links_cfg = os.path.join(get_package_share_directory("hiros_k4abt_converter"), "config", "links_config.yaml")

    k4abt_converter = Node(
        package="hiros_k4abt_converter",
        executable="hiros_k4abt_converter",
        name="k4abt_converter",
        namespace="pose_estimation",
        output="screen",
        parameters=[
            {"input_topic": f"/{camera_name}/body_tracking_data"},
            {"output_topic": f"{camera_name}/skeleton_group"},
            {"publish_tfs": False},
            {"publish_skeleton_group": True},
            {"publish_in_global_reference_frame": False},
            {"global_reference_frame": ""},
            {"min_confidence": k4a_min_confidence},
            kinect_joints_cfg,
            kinect_links_cfg,
        ],
    )

    skel_publisher = Node(
        package="hiros_skeleton_publisher",
        executable="hiros_skeleton_publisher",
        name="skeleton_publisher",
        namespace="pose_estimation",
        output="screen",
        parameters=[
            {"input_topic": f"{camera_name}/skeleton_group"},
            {"output_topic": [camera_name, "/body", body_number, "/skeleton"]},
            {"criterion": "closest_to"},
            {"frame": world_frame_id},
            {"id": -1},
            {"idx": -1},
            {
                "ids": [
                    -1,
                ]
            },
            {"publish_tfs": True},
            {"skeleton_id": skeleton_id},
        ],
    )

    k4a_launch_with_namespace = GroupAction(
        actions=[
            PushRosNamespace(TextSubstitution(text=camera_name)),
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(os.path.join(get_package_share_directory("azure_kinect_ros_driver"), "launch/k4a.launch.py")),
                launch_arguments={
                    "depth_enabled": "true",
                    "depth_mode": "NFOV_UNBINNED",
                    "depth_unit": "16UC1",
                    "color_enabled": "true",
                    "color_format": "bgra",
                    "color_resolution": "1080P",
                    "fps": "30",
                    "point_cloud": "true",
                    "rgb_point_cloud": "true",
                    "point_cloud_in_depth_frame": "true",
                    "required": "false",
                    "sensor_sn": '""',
                    "recording_file": '""',
                    "recording_loop_enabled": "false",
                    "body_tracking_enabled": "true",
                    "body_tracking_smoothing_factor": "0.0",
                    "rescale_ir_to_mono8": "false",
                    "ir_mono8_scaling_factor": "1.0",
                    "imu_rate_target": "0",
                    "wired_sync_mode": "0",
                    "subordinate_delay_off_master_usec": "0",
                    "tf_prefix": camera_name + "_",
                }.items(),
            ),
        ]
    )

    # ld.add_action(k4a_launch_with_namespace)
    ld.add_action(k4abt_converter)
    ld.add_action(skel_publisher)

    return ld
