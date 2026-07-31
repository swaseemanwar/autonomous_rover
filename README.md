# Autonomous Rover

A differential-drive rover project built with **ROS 2 Jazzy** and **Gazebo Harmonic**, structured in two parallel tracks:

| Track | Packages | Description |
|---|---|---|
| **Simulation** | `rover_sim`, `rover_interfaces`, `rover_system`, `rov_vision` | Full Gazebo sim — virtual LIDAR, camera, SLAM, Nav2, object detection |
| **Real hardware** *(in progress)* | `rov_description`, `rov_gazebo`, `rov_navigation`, `rov_bringup` | Physical rover with RPLIDAR A1, to replace the sim sensors |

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
| ros-jazzy-joint-state-publisher-gui | latest |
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
  ros-jazzy-joint-state-publisher-gui \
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

### 1 — Simulation only (Gazebo + rover + obstacles)

```bash
ros2 launch rover_sim gazebo_rover.launch.py
```

This starts:
- Gazebo Harmonic with the rover spawned in an empty world
- Three coloured obstacles (red box, yellow cylinder, purple sphere)
- ROS-GZ bridges for `/cmd_vel`, `/odom`, `/scan`, `/clock`, `/camera/image_raw`, `/camera/camera_info`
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

```bash
source install/setup.bash
ros2 launch nav2_bringup navigation_launch.py \
  use_sim_time:=true \
  params_file:=$(ros2 pkg prefix rov_navigation)/share/rov_navigation/config/nav2_params.yaml \
  map:=~/my_map.yaml
```

Then send a goal from RViz2 using **2D Nav Goal**.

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
| `/scan` | `sensor_msgs/LaserScan` | ← Gazebo | LIDAR point cloud |
| `/clock` | `rosgraph_msgs/Clock` | ← Gazebo | Simulation time |
| `/camera/image_raw` | `sensor_msgs/Image` | ← Gazebo | Raw camera feed (640×480) |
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
| `rover_interfaces` | ament_cmake | Custom message/service definitions (shared with hardware) |
| `rover_system` | ament_python | System-level utilities (shared with hardware) |
| `rov_vision` | ament_python | Camera object detection node (works in sim and on hardware) |

### Real-hardware packages *(in progress — not yet launchable)*

| Package | Type | Purpose |
|---|---|---|
| `rov_description` | ament_cmake | Hardware URDF/xacro for physical rover with real RPLIDAR A1 |
| `rov_gazebo` | ament_cmake | Gazebo physics/bridge config tuned for hardware-matched simulation |
| `rov_navigation` | ament_cmake | SLAM, AMCL, and Nav2 parameter files |
| `rov_bringup` | ament_python | Hardware bringup launch (brings up real sensors and drivers) |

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

**SLAM map drifting**
The `throttle_scans: 5` setting in `slam_params.yaml` reduces scan rate to prevent TF queue overflow. Increase if map quality is poor on faster hardware.

**Camera image not showing**
```bash
ros2 topic echo --no-arr /camera/image_raw
```
If no messages, check the bridge: `ros2 node list | grep bridge`

**Build fails: missing packages**
```bash
rosdep install --from-paths src --ignore-src -r -y
```
