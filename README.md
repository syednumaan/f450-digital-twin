# F450 Quadcopter Digital Twin (ArduPilot SITL + Gazebo Harmonic)

A sim-to-real digital twin of an F450 quadcopter (RadioLink CrossFlight V1.1 / ArduPilot) built with Gazebo Harmonic, ArduPilot SITL, and ROS 2.

## Roadmap
- [x] **Phase 1:** Base simulation pipeline (ArduPilot SITL + Gazebo Harmonic + `ardupilot_gazebo` plugin) verified with Iris hover test.
- [x] **Phase 2:** Custom F450 SDF/Xacro model (450 mm wheelbase, mass, inertia tensor, propulsion tuning).
- [x] **Phase 3:** CrossFlight V1.1 `.param` mirror for SITL.
- [x] **Phase 4:** ROS 2 (MAVROS / DDS) offboard control and sensor integration.

---

## Phase 1: Base Simulation Stack (Ubuntu 24.04 + Gazebo Harmonic)

### 1. ArduPilot SITL Setup
```bash
cd ~
git clone --recurse-submodules [https://github.com/ArduPilot/ardupilot.git](https://github.com/ArduPilot/ardupilot.git)
cd ardupilot
Tools/environment_install/install-prereqs-ubuntu.sh -y
. ~/.profile
```

> **Ubuntu 24.04 Fix (`wxpython` build hang):**
> 1. `sudo apt install -y python3-wxgtk4.0`
> 2. `sed -i 's/include-system-site-packages = false/include-system-site-packages = true/' ~/venv-ardupilot/pyvenv.cfg`
> 3. `sed -i 's/wxpython//g' ~/ardupilot/Tools/environment_install/install-prereqs-ubuntu.sh`
> 4. Re-run `install-prereqs-ubuntu.sh -y` and `. ~/.profile`.

### 2. Build the `ardupilot_gazebo` Plugin
```bash
sudo apt install -y rapidjson-dev libopencv-dev \
  libgstreamer1.0-dev libgstreamer-plugins-base1.0-dev \
  gstreamer1.0-plugins-bad gstreamer1.0-libav gstreamer1.0-gl

cd ~
git clone [https://github.com/ArduPilot/ardupilot_gazebo.git](https://github.com/ArduPilot/ardupilot_gazebo.git)
cd ardupilot_gazebo
mkdir build && cd build
cmake .. -DCMAKE_BUILD_TYPE=RelWithDebInfo
make -j$(nproc)
```

Export Gazebo paths in `~/.bashrc`:
```bash
echo 'export GZ_SIM_SYSTEM_PLUGIN_PATH=$HOME/ardupilot_gazebo/build:${GZ_SIM_SYSTEM_PLUGIN_PATH}' >> ~/.bashrc
echo 'export GZ_SIM_RESOURCE_PATH=$HOME/ardupilot_gazebo/models:$HOME/ardupilot_gazebo/worlds:${GZ_SIM_RESOURCE_PATH}' >> ~/.bashrc
source ~/.bashrc
```

### 3. Launch & Hover Verification
**Terminal 1 (Gazebo):**
```bash
gz sim -v4 -r iris_runway.sdf
```

**Terminal 2 (ArduPilot SITL):**
```bash
source ~/venv-ardupilot/bin/activate
sim_vehicle.py -v ArduCopter -f gazebo-iris --model JSON --map --console
```

**MAVProxy Commands:**
```text
param set FRAME_CLASS 1
param set FRAME_TYPE 1
# Restart sim_vehicle.py after setting frame parameters
mode guided
arm throttle
takeoff 5
mode land
```



---

## Phase 2: Custom F450 Model
- **Baseline Specs:** 1.30 kg AUW, 450 mm diagonal X-frame (motors at ±0.159 m), 1045 props, top-mounted 3S LiPo.
- **Files:** `models/f450/model.sdf`, `models/f450/model.config`, `worlds/f450_runway.sdf`.

### Launch F450 Simulation
Add the repo to `GZ_SIM_RESOURCE_PATH` in `~/.bashrc`:
```bash
export GZ_SIM_RESOURCE_PATH=$HOME/f450-digital-twin/models:$HOME/f450-digital-twin/worlds:${GZ_SIM_RESOURCE_PATH}
```

**Terminal 1 (Gazebo):**
```bash
gz sim -v4 -r f450_runway.sdf
```

**Terminal 2 (ArduPilot SITL):**
```bash
source ~/venv-ardupilot/bin/activate
sim_vehicle.py -v ArduCopter -f gazebo-iris --model JSON --map --console
```

---

## Phase 3: CrossFlight V1.1 Parameter Mirror
- **File:** `params/f450_sitl.param`
- **Configured Parameters:** Quad-X frame (`FRAME_CLASS=1`, `FRAME_TYPE=1`), 30° max tilt (`ANGLE_MAX=3000`), 42% hover throttle (`MOT_THST_HOVER=0.42`), and 15 m RTL altitude (`RTL_ALT=1500`).

### Launch SITL with F450 Parameters
```bash
source ~/venv-ardupilot/bin/activate
sim_vehicle.py -v ArduCopter -f gazebo-iris --model JSON \
  --add-param-file=$HOME/f450-digital-twin/params/f450_sitl.param -w --map --console
```


---

## Phase 4: ROS 2 Jazzy + MAVROS Offboard Control
- **Script:** `scripts/autonomous_takeoff.py`
- **Capabilities:** Switches to `GUIDED`, arms motors, takes off to 5 m, hovers for 8 seconds, and lands via ROS 2 MAVROS services.

### Install MAVROS
```bash
sudo apt update
sudo apt install -y ros-jazzy-mavros ros-jazzy-mavros-extras
sudo ros2 run mavros install_geographiclib_datasets.sh
```

### Launch Full Stack
1. **Terminal 1 (Gazebo):** `gz sim -v4 -r f450_runway.sdf`
2. **Terminal 2 (ArduPilot SITL):**
   ```bash
   source ~/venv-ardupilot/bin/activate
   sim_vehicle.py -v ArduCopter -f gazebo-iris --model JSON \
     --add-param-file=$HOME/f450-digital-twin/params/f450_sitl.param --map --console
   ```
  # including the path
   ~/ardupilot/Tools/autotest/sim_vehicle.py -v ArduCopter -f gazebo-iris --model JSON \
  --add-param-file=$HOME/f450-digital-twin/params/f450_sitl.param --map --console

   
   In MAVProxy, run `output add 127.0.0.1:14551`.
4. **Terminal 3 (MAVROS):**
   ```bash
   source /opt/ros/jazzy/setup.bash
   ros2 launch mavros apm.launch fcu_url:=udp://:14551@
   ```
5. **Terminal 4 (Autonomous Flight):**
   ```bash
   source /opt/ros/jazzy/setup.bash
   python3 ~/f450-digital-twin/scripts/autonomous_takeoff.py
   ```
