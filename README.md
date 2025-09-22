# ROS2 Autonomous Docking Controller
<img src="photos/docking.jpeg" width="500"/>

## Overview
This ROS2 Humble project implements an autonomous docking controller for robots in Gazebo. The robot uses LIDAR and TF to locate and approach a red AR marker while avoiding obstacles safely.

## Features
- Marker-based autonomous docking
- Real-time LIDAR obstacle avoidance
- Easy Gazebo simulation setup
- Written in ROS2 Python with TF2 and sensor fusion

## Setup

### Prerequisites
- ROS2 Humble
- Gazebo and RViz2 installed
- TurtleBot3 or other simulated robot

### Installation

git clone https://github.com/samshoni/ros2_autonomous_docking.git
cd ~/slam_ws
colcon build --packages-select docking_controller
source install/setup.bash

text

### Usage

1. Launch Gazebo with robot world
2. Spawn AR marker and publish transform
3. Run the docking node:

ros2 run docking_controller docking_node

text

## Author
- samshoni, Kerala, India

## License
Apache License 2.0

