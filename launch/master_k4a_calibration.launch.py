import os
import yaml
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    ld = LaunchDescription()

    declare_world_tag_id_arg = DeclareLaunchArgument("world_tag_id", default_value="0", description="ID of the tag to be used as world reference")
    ld.add_action(declare_world_tag_id_arg)

    world_tag_id = LaunchConfiguration("world_tag_id")
    global_reference_frame = "world"

    config_files = ["tags_36h11.yaml"]
    max_pose_stdev = 0.005

    camera_name_config = os.path.join(get_package_share_directory("pose_estimation_launch"), "config", "camera_names.yaml")
    with open(camera_name_config, "r") as file:
        config = yaml.safe_load(file)
        cameras = config["cameras"]
    camera_frames = [f"{camera}_rgb_camera_link" for camera in cameras]

    tags = []
    for config in config_files:
        # Define tag configurations
        tag_config = os.path.join(get_package_share_directory("pose_estimation_launch"), "config/tags", config)

        # Load and modify YAML file
        with open(tag_config, "r") as file:
            config = yaml.safe_load(file)

        # Generate frames automatically
        if "frames" not in config["/**"]["ros__parameters"]["tag"]:
            tag_ids = config["/**"]["ros__parameters"]["tag"]["ids"]
            if not tag_ids:  # If no tags are defined, generate n tags - 587 is the maximum number of tags in the 36h11 family
                tag_ids = list(range(587))
            for camera_name in cameras:
                tags += [f"tag_{id}_{camera_name}" for id in tag_ids]
        else:
            tags += config["/**"]["ros__parameters"]["tag"]["frames"]  # Must contain tag ids and the camera name

    node = Node(
        package="hiros_apriltag_calibration",
        executable="hiros_apriltag_calibration",
        name="apriltag_calibration",
        namespace="k4a_calibration",
        output="screen",
        parameters=[
            {"max_pose_stdev": max_pose_stdev},
            {"global_reference_frame": global_reference_frame},
            {"world_tag_id": world_tag_id},
            {"cameras": cameras},
            {"camera_frames": camera_frames},
            {"tags": tags},
        ],
    )

    ld.add_action(node)
    return ld
