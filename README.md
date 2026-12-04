# F450 Quadcopter Digital Twin (ArduPilot SITL + Gazebo Harmonic)

A sim-to-real digital twin of an F450 quadcopter (RadioLink CrossFlight V1.1 / ArduPilot) built with Gazebo Harmonic, ArduPilot SITL, and ROS 2.

## Roadmap
- [x] **Phase 1:** Base simulation pipeline (ArduPilot SITL + Gazebo Harmonic + `ardupilot_gazebo` plugin) verified with Iris hover test.
- [ ] **Phase 2:** Custom F450 SDF/Xacro model (450 mm wheelbase, mass, inertia tensor, propulsion tuning).
- [ ] **Phase 3:** CrossFlight V1.1 `.param` mirror for SITL.
- [ ] **Phase 4:** ROS 2 (MAVROS / DDS) offboard control and sensor integration.

---

## Phase 1: Base Simulation Stack (Ubuntu 24.04 + Gazebo Harmonic)

### 1. ArduPilot SITL Setup
```bash
cd ~
git clone --recurse-submodules [https://github.com/ArduPilot/ardupilot.git](https://github.com/ArduPilot/ardupilot.git)
cd ardupilot
Tools/environment_install/install-prereqs-ubuntu.sh -y
. ~/.profile