# pose_estimation_launch

ROS 2 launch files and configuration for multi-sensor human pose estimation (Xsens MVN and Azure Kinect) and AprilTag camera calibration in the [**RT-HMP**](https://github.com/MichaelVanuzzo/rt-hmp) (Real-Time Human Motion Prediction) framework.

## Dependencies

- ROS 2 (tested with Humble and Jazzy)
- ROS 2 packages from [`pose-estimation`](https://github.com/MichaelVanuzzo/pose-estimation):
  - `xsens_mvn_driver`
  - `hiros_mvn_converter`
  - `azure_kinect_ros_driver`
  - `hiros_k4abt_converter`
  - `hiros_skeleton_publisher`
  - `hiros_skeleton_visualizer`
  - `skeleton_aligner`
  - `hiros_apriltag_calibration`
  - `apriltag_ros`

## Launch Files Overview

| Launch File | Purpose |
| :--- | :--- |
| `pose_estimation.launch.py` | Full multi-sensor pipeline: Xsens MVN + Azure Kinect + automatic `skeleton_aligner` + optional RViz visualizers. |
| `mvn_pose_estimation.launch.py` | Xsens MVN only (`xsens_mvn_driver` + `hiros_mvn_converter`). |
| `k4a_pose_estimation.launch.py` | Azure Kinect only (`azure_kinect_ros_driver` + `hiros_k4abt_converter` + `hiros_skeleton_publisher`). |
| `mvn_record_bag.launch.py` | Stream from Xsens MVN and record all topics into a ROS 2 bag. |
| `mvn_play_bag.launch.py` | Replay a recorded Xsens MVN bag in a loop and run `hiros_mvn_converter`. |
| `slave_k4a_calibration.launch.py` | Camera calibration detector node (run on each PC connected to an Azure Kinect; uses `tags_36h11.yaml`). |
| `slave_panda_calibration.launch.py` | AprilTag detector for Franka Emika Panda calibration (run on the camera PC; uses `tags_41h12_panda.yaml`). |
| `master_k4a_calibration.launch.py` | Multi-camera AprilTag calibration master node (run on the main PC; exposes acquisition start/stop services). |

---

## Workflows & Usage

### 1. Multi-Camera / Robot Calibration (AprilTag Master-Slave)

Use this workflow when calibrating one or more Azure Kinect cameras relative to a global `world` frame (defined by a reference AprilTag) or a Franka Emika Panda robot.

#### Step 1: Configure camera names and tags
1. Edit `config/camera_names.yaml` on each PC:
   - `camera_name`: name of the Azure Kinect attached to that PC (e.g., `"k4a01"`).
   - `cameras`: list of all Azure Kinect cameras participating in calibration (e.g., `["k4a01", "k4a02"]`), used by the master node.
2. Check tag sizes and IDs in `config/tags/tags_36h11.yaml` (multi-camera calibration) or `config/tags/tags_41h12_panda.yaml` (Panda robot tags).

#### Step 2: Launch the Slave detector on each camera PC
On each PC connected to an Azure Kinect camera, launch the detector node (starts `azure_kinect_ros_driver` with body tracking disabled and `apriltag_ros` under namespace `/<camera_name>`):

```bash
# For camera-to-world / multi-camera calibration (36h11 tags):
ros2 launch pose_estimation_launch slave_k4a_calibration.launch.py

# Or, for Franka Panda AprilTag detection (41h12 tags):
ros2 launch pose_estimation_launch slave_panda_calibration.launch.py
```

#### Step 3: Launch the Master calibration node on the main PC
Launch `hiros_apriltag_calibration` under namespace `/k4a_calibration`, specifying the AprilTag ID that defines the `world` reference frame:

```bash
ros2 launch pose_estimation_launch master_k4a_calibration.launch.py world_tag_id:=0
```

Wait until the master node prints `Found all root frames` (confirming it sees the TF trees of all cameras listed in `config/camera_names.yaml`).

#### Step 4: Start and stop calibration acquisition via ROS 2 services
Keep the AprilTags stationary and clearly visible to the cameras (including the reference `world_tag_id` and shared tags visible across camera pairs), then start acquisition, wait a few seconds to collect stable detections, and stop acquisition to optimize and save the camera transforms:

```bash
# Start collecting AprilTag transforms:
ros2 service call /k4a_calibration/start_acquisition std_srvs/srv/Trigger "{}"

# Stop acquisition, optimize camera poses, broadcast static TFs, and save YAML:
ros2 service call /k4a_calibration/stop_acquisition std_srvs/srv/Trigger "{}"
```

#### Step 5: Reuse the saved calibration
When `stop_acquisition` completes, `hiros_apriltag_calibration` saves the estimated camera poses to:

```text
<install_prefix>/share/hiros_apriltag_calibration/config/camera_poses_<timestamp>.yaml
```

To broadcast those static camera TFs in future sessions without recalibrating, copy or rename the generated file to `camera_poses.yaml` in the same `config/` folder and run:

```bash
ros2 launch hiros_apriltag_calibration tf_publisher.launch.py
```

---

### 2. Live Human Pose Estimation

#### A. Combined Xsens MVN + Azure Kinect + Automatic Alignment (Recommended for multi-sensor setups)
Launches both Xsens MVN and Azure Kinect pipelines together with `skeleton_aligner` and optional RViz marker visualizers:

```bash
ros2 launch pose_estimation_launch pose_estimation.launch.py host_ip:=<IP_ADDRESS>
```

- Configure Xsens MVN Analyze/Animate Network Streamer to stream UDP packets on port `9763` to `<IP_ADDRESS>`.
- `skeleton_aligner` runs continuously and automatically aligns the Xsens reference frame (`xsens_world`) to the Azure Kinect root frame using the joint correspondences in `config/marker_ids.yaml` (weighted average with `weight = 0.98`), broadcasting the alignment transform on `/tf_static`. No manual service call is required for `skeleton_aligner`.

| Argument | Default | Description |
| :--- | :--- | :--- |
| `host_ip` | *(required)* | IP address of this machine (must match the destination IP configured in Xsens MVN). |
| `visualize` | `true` | Enable RViz `hiros_skeleton_visualizer` marker nodes (`true` or `false`). |
| `suit_number` | `0` | Xsens MVN suit index. |
| `mvn_skeleton_id` | `10` | Skeleton ID assigned by `hiros_mvn_converter`. |
| `body_number` | `0` | Azure Kinect tracked body index. |
| `k4a_skeleton_id` | `20` | Skeleton ID assigned by `hiros_skeleton_publisher`. |

Main published topics:
- `/pose_estimation/xsens/mvn/suit<suit_number>/skeleton` (`hiros_skeleton_msgs/StampedSkeleton`)
- `/pose_estimation/<camera_name>/body<body_number>/skeleton` (`hiros_skeleton_msgs/StampedSkeleton`)
- `/pose_estimation/xsens/mvn/suit<suit_number>/skeleton/markers` and `/pose_estimation/<camera_name>/body<body_number>/skeleton/markers` (`visualization_msgs/MarkerArray`, when `visualize:=true`)

#### B. Xsens MVN Only
Launches `xsens_mvn_driver` (UDP port `9763`, namespace `/xsens/mvn`) and `hiros_mvn_converter` (publishing `/pose_estimation/xsens/mvn/suit<suit_number>/skeleton` and skeleton TFs):

```bash
ros2 launch pose_estimation_launch mvn_pose_estimation.launch.py host_ip:=<IP_ADDRESS>
```

Optional arguments: `suit_number` (default `0`), `skeleton_id` (default `10`).

#### C. Azure Kinect Only
Uses `camera_name` from `config/camera_names.yaml` and launches `azure_kinect_ros_driver` (with body tracking enabled), `hiros_k4abt_converter`, and `hiros_skeleton_publisher` (selecting the body closest to `world` and publishing `/pose_estimation/<camera_name>/body<body_number>/skeleton`):

```bash
ros2 launch pose_estimation_launch k4a_pose_estimation.launch.py
```

Optional arguments: `body_number` (default `0`), `skeleton_id` (default `20`).

---

### 3. Record and Replay Xsens MVN ROS 2 Bags

Record raw Xsens MVN streams into a ROS 2 bag (`xsens_mvn_driver` + `ros2 bag record -a`):

```bash
ros2 launch pose_estimation_launch mvn_record_bag.launch.py host_ip:=<IP_ADDRESS> bag_name:=<BAG_NAME>
```

Replay a recorded bag in a loop (`ros2 bag play --loop`) and convert raw kinematics into `/pose_estimation/xsens/mvn/suit<suit_number>/skeleton` via `hiros_mvn_converter`:

```bash
ros2 launch pose_estimation_launch mvn_play_bag.launch.py bag_name:=<BAG_NAME>
```

Optional arguments for `mvn_play_bag.launch.py`: `suit_number` (default `0`), `skeleton_id` (default `10`).

---

## Configuration Files

- `config/camera_names.yaml`: local camera name (`camera_name`) used by K4A launch files and full camera list (`cameras`) used by `master_k4a_calibration.launch.py`.
- `config/marker_ids.yaml`: translation and rotation marker ID correspondences between Azure Kinect and Xsens MVN skeletons used by `skeleton_aligner`.
- `config/tags/`: AprilTag detector configurations (`tags_36h11.yaml`, `tags_41h12.yaml`, `tags_41h12_panda.yaml`).

## Citation

If you use this package or the RT-HMP framework, please cite:

```bibtex
@article{vanuzzo2026rthmp,
  title   = {RT-HMP: A Modular and Extensible Framework for Real-Time Human Motion Prediction},
  author  = {Vanuzzo, Michael and Amadio, Fabio and Guidolin, Mattia and Ivaldi, Serena and Reggiani, Monica},
  journal = {IEEE Robotics and Automation Letters},
  volume  = {11},
  number  = {11},
  pages   = {13207--13214},
  month   = {nov},
  year    = {2026},
  doi     = {10.1109/LRA.2026.3737043}
}
```

## License

Apache License 2.0; see [LICENSE](LICENSE).
