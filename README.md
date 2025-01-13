# Pose Estimation Launch

This repository contains launch files for configuring and running a pose estimation system using ROS 2. The package integrates multiple nodes, including `xsens_mvn_driver`, `hiros_mvn_converter`, `hiros_skeleton_publisher`, and `hiros_skeleton_visualizer`.

## Description

The `pose_estimation_launch` package provides launch files to:

- Start the Xsens MVN driver for motion data acquisition.
- Convert the acquired data into a usable format using the `hiros_mvn_converter` node.
- Publish and visualize skeleton data using the `hiros_skeleton_publisher` and `hiros_skeleton_visualizer` nodes.
- Record or replay data using ROS 2 bag files.

## Requirements

- ROS 2 (tested with Humble and Jazzy)
- Required ROS 2 packages:
  - `xsens_mvn_driver`
  - `hiros_mvn_converter`
  - `hiros_skeleton_publisher`
  - `hiros_skeleton_visualizer`

## Usage

### 1. Launch the Pose Estimation System

To start the full pose estimation system, use the main launch file. This file starts all the necessary nodes for acquiring, converting, publishing, and visualizing skeleton data.
Run the following command:
```bash
ros2 launch pose_estimation_launch pose_estimation.launch.py host_destination:=<IP_ADDRESS>
```
Replace <IP_ADDRESS> with the IP address of your machine.

### 2. Record Data with ROS 2 Bag
To record data into a ROS 2 bag file, use the dedicated launch file:
```bash
ros2 launch pose_estimation_launch record_bag.launch.py host_destination:=<IP_ADDRESS> bag_name:=<BAG_FILE_NAME>
```
Replace <IP_ADDRESS> with the IP address of your machine.
Replace <BAG_FILE_NAME> with the desired name for the bag file.

### 3. Replay Data from a ROS 2 Bag
To replay recorded data from a ROS 2 bag file, use the dedicated launch file:
```bash
ros2 launch pose_estimation_launch play_bag.launch.py bag_name:=<BAG_FILE_NAME>
```
```bash
ros2 launch pose_estimation_launch play_bag_plus_visualize.launch.launch.py bag_name:=<BAG_FILE_NAME>
```
Replace <BAG_FILE_NAME> with the name of the bag file to replay.

## Launch Files
- `pose_estimation.launch.py` starts the following nodes:
  - `xsens_mvn_driver`: Acquires motion data from the Xsens system.
  - `hiros_mvn_converter`: Converts the acquired data into a usable format.
  - `hiros_skeleton_publisher`: Publishes skeleton data.
  - `hiros_skeleton_visualizer`: Visualizes skeleton data.

- `record_bag.launch.py` starts `xsens_mvn_driver` and records all data into a ROS 2 bag file.

- `play_bag.launch.py` replays data from a ROS 2 bag file and starts `hiros_mvn_converter`.

- `play_bag_plus_visualize.launch.py` replays data from a ROS 2 bag file and starts the following nodes:
  - `hiros_mvn_converter`: Converts the acquired data into a usable format.
  - `hiros_skeleton_publisher`: Publishes skeleton data.
  - `hiros_skeleton_visualizer`: Visualizes skeleton data.
    
