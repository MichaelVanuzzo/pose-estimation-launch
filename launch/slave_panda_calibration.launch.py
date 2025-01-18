import os
from ament_index_python.packages import get_package_share_directory

import subprocess

from launch import LaunchDescription
from launch.actions import GroupAction
from launch_ros.actions import PushRosNamespace
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import TextSubstitution
from launch_ros.actions import Node

import yaml


def get_ros_distro():
    """Get the current ROS 2 distribution."""
    try:
        ros_distro = os.environ.get("ROS_DISTRO", "").lower()
        if ros_distro in ["humble", "jazzy"]:
            return ros_distro

        result = subprocess.run(["ros2", "--version"], capture_output=True, text=True)
        if "humble" in result.stdout.lower():
            return "humble"
        elif "jazzy" in result.stdout.lower():
            return "jazzy"
    except:
        pass
    return "humble"


def convert_debug_param(config, ros_distro):
    """Convert debug parameter based on ROS distribution."""
    refine_value = config["/**"]["ros__parameters"]["detector"]["refine"]
    debug_value = config["/**"]["ros__parameters"]["detector"]["debug"]
    if ros_distro == "humble":
        # Convert boolean to 0/1 for Humble
        config["/**"]["ros__parameters"]["detector"]["refine"] = 1 if refine_value else 0
        config["/**"]["ros__parameters"]["detector"]["debug"] = 1 if debug_value else 0

    # For Jazzy keep the boolean value
    return config


def generate_launch_description():
    ld = LaunchDescription()
    ros_distro = get_ros_distro()

    # Read camera name from configuration file
    camera_name_config = os.path.join(get_package_share_directory("pose_estimation_launch"), "config", "camera_names.yaml")
    with open(camera_name_config, "r") as file:
        camera_name = yaml.safe_load(file)["camera_name"]

    # Define topics
    image_topic = "rgb/image_rect"
    info_topic = "rgb/camera_info"

    # Define tag configurations
    tag_config = os.path.join(get_package_share_directory("pose_estimation_launch"), "config/tags", "tags_41h12_panda.yaml")

    # Load and modify YAML file
    with open(tag_config, "r") as file:
        config = yaml.safe_load(file)

    # Generate frames automatically
    if "frames" not in config["/**"]["ros__parameters"]["tag"]:
        tag_ids = config["/**"]["ros__parameters"]["tag"]["ids"]
        if len(tag_ids) == 0:  # If no tags are defined, generate n tags - 587 is the maximum number of tags in the 36h11 family
            tag_ids = list(range(587))
            config["/**"]["ros__parameters"]["tag"]["ids"] = tag_ids
        config["/**"]["ros__parameters"]["tag"]["frames"] = [f"tag_{id}_{camera_name}" for id in tag_ids]

    # Convert debug parameter based on ROS distribution
    config = convert_debug_param(config, ros_distro)

    # Create temporary config file with modified parameters
    temp_config = f"/tmp/{camera_name}_temp_tag_config.yaml"
    with open(temp_config, "w") as file:
        yaml.dump(config, file)

    # Launch AprilTag node
    apriltag_node = Node(
        package="apriltag_ros",
        executable="apriltag_node",
        name="apriltag",
        namespace=camera_name,
        parameters=[temp_config],
        remappings=[("image_rect", image_topic), ("camera_info", info_topic)],
        output="screen",
    )

    # Launch K4A camera with namespace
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
                    "body_tracking_enabled": "false",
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

    # Add actions to launch description
    ld.add_action(apriltag_node)
    ld.add_action(k4a_launch_with_namespace)

    return ld
