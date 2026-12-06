# Autonomous Rover

A differential-drive rover project built with **ROS 2 Jazzy** and **Gazebo Harmonic**, structured in two parallel tracks:

| Track | Packages | Description |
|---|---|---|
| **Simulation** | `rover_sim`, `rov_vision` | Full Gazebo sim — virtual LIDAR, camera, SLAM, Nav2, object detection |
| **Real hardware** *(in progress)* | `rov_description`, `rov_gazebo`, `rov_navigation` | Physical rover with RPLIDAR A1, to replace the sim sensors |

> **If you're here to run the simulation, use the `rover_sim` package.** The `rov_*` packages are the hardware-targeted refactor and are not yet complete.

---

## Architecture

```
Gazebo Harmonic
  ├── Rover model (rover.xacro)
  │     ├── DiffDrive plugin  →  /odom, /cmd_vel
  │     ├── GPU LIDAR         →  /scan
  │     └── Camera            →  /camera/image_raw, /camera/camera_info
  └── ROS-GZ Bridge (inline)

ROS 2 Jazzy
  ├── robot_state_publisher   (TF tree)
  ├── robot_localization EKF  (/odom → fused odometry)
  ├── slam_toolbox            (/scan → /map)
  ├── nav2                    (/map → autonomous navigation)
  └── rov_vision              (/camera/image_raw → /camera/detections)
```

---

## Prerequisites

| Dependency | Version |
|---|---|
| ROS 2 | Jazzy |
| Gazebo | Harmonic |
| ros-jazzy-ros-gz-bridge | latest |
| ros-jazzy-slam-toolbox | latest |
| ros-jazzy-nav2-bringup | latest |
| ros-jazzy-robot-localization | latest |
| python3-opencv | ≥ 4.5 |
| python3-cv-bridge | latest |

Install all at once:

```bash
sudo apt update && sudo apt install -y \
  ros-jazzy-ros-gz-bridge \
  ros-jazzy-ros-gz-sim \
  ros-jazzy-slam-toolbox \
  ros-jazzy-nav2-bringup \
  ros-jazzy-robot-localization \
  python3-opencv \
  python3-cv-bridge
```

---

## Setup

```bash
# 1. Clone
git clone https://github.com/swaseemanwar/autonomous_rover.git
cd autonomous_rover

# 2. Source ROS 2
source /opt/ros/jazzy/setup.bash

# 3. Install dependencies
rosdep install --from-paths src --ignore-src -r -y

# 4. Build
colcon build --symlink-install

# 5. Source the workspace
source install/setup.bash
```

---

## Launch

### Complete stack (recommended)

Start the Gazebo server, rover, ROS-Gazebo bridges, EKF odometry, SLAM, Nav2,
and RViz with one command:

```bash
ros2 launch rover_sim bringup.launch.py
```

The Gazebo 3-D client and camera object detection are disabled by default so
the simulator clock can keep up with real time. Enable either when needed:

```bash
ros2 launch rover_sim bringup.launch.py gazebo_gui:=true vision:=true
```

Components can be disabled independently when debugging:

```bash
ros2 launch rover_sim bringup.launch.py \
  slam:=false navigation:=false rviz:=false
```

In RViz, wait for the map and costmaps to appear, then select **2D Goal Pose**
from the toolbar and click-drag on a free location in the map. Nav2 will plan
and drive the rover to the selected pose.

### 1 — Simulation only (Gazebo + rover + obstacles)

```bash
ros2 launch rover_sim gazebo_rover.launch.py
```

This starts:
- Gazebo Harmonic with the rover and five coloured obstacles
- ROS-GZ bridges for motion, odometry, joints, LIDAR, clock, and camera topics
- `robot_state_publisher` and EKF odometry

### 2 — SLAM (map building)

Open a second terminal after the sim is running:

```bash
source install/setup.bash
ros2 launch rover_sim slam.launch.py
```

Visualise in RViz:

```bash
rviz2
# Add: Map (/map), LaserScan (/scan), RobotModel
```

Drive the rover to build a map:

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

Save the map:

```bash
ros2 run nav2_map_server map_saver_cli -f ~/my_map
```

### 3 — Autonomous Navigation (Nav2)

Navigation runs on the live SLAM map and is started by the complete stack:

```bash
ros2 launch rover_sim bringup.launch.py
```

To start it on its own (with the simulation and SLAM already running):

```bash
source install/setup.bash
ros2 launch rover_sim navigation.launch.py
```

Then send a goal from RViz2 using **2D Goal Pose**.

### 4 — Object Detection (camera)

```bash
source install/setup.bash
ros2 launch rov_vision object_detection.launch.py
```

View the annotated camera feed:

```bash
ros2 run rqt_image_view rqt_image_view /camera/detections/image
```

Watch detection output:

```bash
ros2 topic echo /camera/detections
```

---

## Topics

| Topic | Type | Direction | Description |
|---|---|---|---|
| `/cmd_vel` | `geometry_msgs/Twist` | → Gazebo | Drive commands |
| `/odom` | `nav_msgs/Odometry` | ← Gazebo | Raw wheel odometry |
| `/scan` | `sensor_msgs/LaserScan` | ← Gazebo | 2D lidar ranges |
| `/clock` | `rosgraph_msgs/Clock` | ← Gazebo | Simulation time |
| `/camera/image_raw` | `sensor_msgs/Image` | ← Gazebo | Raw camera feed (320×240) |
| `/camera/camera_info` | `sensor_msgs/CameraInfo` | ← Gazebo | Camera intrinsics |
| `/camera/detections/image` | `sensor_msgs/Image` | ← rov_vision | Annotated detection view |
| `/camera/detections` | `std_msgs/String` | ← rov_vision | JSON detection list |
| `/map` | `nav_msgs/OccupancyGrid` | ← slam_toolbox | Occupancy map |

---

## Object Detection

`rov_vision/object_detector` uses OpenCV HSV colour thresholding to detect coloured objects in the camera feed.

Detected classes: `red`, `green`, `blue`, `yellow`

Each detection in `/camera/detections` (JSON):

```json
{
  "count": 2,
  "objects": [
    {
      "class": "red",
      "bbox": {"x": 120, "y": 80, "w": 60, "h": 55},
      "center": {"x": 150, "y": 107},
      "area": 3300.0
    }
  ]
}
```

---

## Packages

### Simulation packages

| Package | Type | Purpose |
|---|---|---|
| `rover_sim` | ament_cmake | Main sim package: URDF/xacro, Gazebo launch, world files, obstacle spawning |
| `rov_vision` | ament_python | Camera object detection node (works in sim and on hardware) |

### Real-hardware packages *(in progress — not yet launchable)*

| Package | Type | Purpose |
|---|---|---|
| `rov_description` | ament_cmake | Hardware URDF/xacro for physical rover with real RPLIDAR A1 |
| `rov_gazebo` | ament_cmake | Gazebo physics/bridge config tuned for hardware-matched simulation |
| `rov_navigation` | ament_cmake | SLAM, AMCL, and Nav2 parameter files |

---

## Troubleshooting

**Gazebo doesn't open / crashes**
```bash
export GZ_VERSION=harmonic
source /opt/ros/jazzy/setup.bash
```

**`/scan` not appearing in RViz**
Check the bridge is running: `ros2 topic list | grep scan`
Make sure the Fixed Frame in RViz is `odom` or `map`.

**Navigation is much slower than the ETA**
Leave `gazebo_gui:=false` and `vision:=false` while navigating. RViz still
shows the map, scan, robot, costmaps, path, and 2D Goal Pose tool.

**SLAM map drifting**
Confirm `/odom/filtered`, `/tf`, and `/scan` are updating and avoid running
multiple copies of `bringup.launch.py` at the same time.

**Camera image not showing**
```bash
ros2 topic echo --no-arr /camera/image_raw
```
If no messages, check the bridge: `ros2 node list | grep bridge`

**Build fails: missing packages**
```bash
rosdep install --from-paths src --ignore-src -r -y
```
