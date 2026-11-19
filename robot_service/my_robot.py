"""Your robot's driver: the one file a lab writes. Fill in every TODO, then check it:

    python3 robot_service/service.py --check --task tasks/<benchmark>/<task>

The robot service (service.py) runs the AI's API, the safety checks, the recording and the operator console, the same
way in every lab; it reaches your robot only through the methods below. fake_driver.py is a working example laid out
like this file (`--driver fake`); driver.py has the full contract.

For every method:
- Units: metres, radians, seconds; quaternions [w, x, y, z]; images uint8 RGB arrays (height, width, 3).
- World frame: the one in section 1 of the task's SOP.md (origin, x, y, z). Every pose and every camera calibration
  below is in it.
- The action vector: one value per entry of JOINTS, in that order, grippers included (0 = closed .. 1 = open here).
- Threads: the service calls these methods from several threads at once (control loop, heartbeat, camera recorder,
  console). read(), command(), hold() and heartbeat() must never wait for images(): grab frames in your own capture
  threads and hand out the latest ones; use one lock per device if your SDK is not thread-safe.
"""
from driver import Driver

TODO = None   # a value you must fill in; the check fails while one is left

# The action vector, in order. This example fits the RoboDojo tasks: two arms of 6 joints and a gripper.
JOINTS = [f"{side}_{j}" for side in ("left", "right")
          for j in ("joint1", "joint2", "joint3", "joint4", "joint5", "joint6", "gripper")]


class MyRobot(Driver):
    def __init__(self):
        # TODO: connect to the controllers, e.g. self.arms = {"left": my_sdk.Arm("192.168.1.10"), ...}
        # TODO: open the cameras; start one capture thread per camera that keeps its latest frame
        # TODO: turn on the controller's watchdog: stop the robot when neither command() nor heartbeat() came for
        #       watchdog_s (info() below). If the service crashes, the robot must not keep moving.
        pass

    def info(self) -> dict:
        """The robot's description, read once at start. Replace every TODO value."""
        return {
            "robot": "my-robot",                         # TODO: a short id, e.g. "ur5e-bimanual"
            "control_hz": 25,                            # TODO: how often command() is called (Hz)
            "joints": [{"name": n, "lo": lo, "hi": hi, "vmax": v} for n, lo, hi, v in zip(
                JOINTS,
                ([-3.1] * 6 + [0.0]) * 2,                # TODO: lower limit of each joint (rad; gripper 0 = closed)
                ([3.1] * 6 + [1.0]) * 2,                 # TODO: upper limit (rad; gripper 1 = open): your safe range
                ([1.5] * 6 + [2.0]) * 2)],               # TODO: max speed (rad/s; gripper: units/s)
            "action_units": "rad; grippers 0 = closed .. 1 = open",
            "home": ([0.0] * 6 + [1.0]) * 2,             # TODO: start pose, one value per joint, within the limits
            # The cameras the AI sees: the names in the task's service.json "cameras". Calibrate them in the world frame.
            #   intrinsic_cv: [[fx, 0, cx], [0, fy, cy], [0, 0, 1]], pixels
            #   extrinsic_cv: 3x4 [R | t], OpenCV axes (x right, y down, z forward), metres;
            #                 static mount: world -> camera; link mount: link -> camera (the link's pose: link_pose())
            "cameras": {
                "cam_head": {"resolution": [640, 480], "intrinsic_cv": TODO,
                             "mount": {"type": "static", "extrinsic_cv": TODO}},
                "cam_left_wrist": {"resolution": [640, 480], "intrinsic_cv": TODO,
                                   "mount": {"type": "link", "link": "left_link6", "extrinsic_cv": TODO}},
                "cam_right_wrist": {"resolution": [640, 480], "intrinsic_cv": TODO,
                                    "mount": {"type": "link", "link": "right_link6", "extrinsic_cv": TODO}},
            },
            "witness_cameras": ["w_top", "w_front"],     # TODO: the judges' cameras (task SOP, section 4); never shown to the AI
            # What read()["proprio"] holds, one name per value; each group is [first column, number of columns, unit].
            # joint_pos is required; most tasks also require tcp_pose (service.json "required_proprio").
            "proprio": {"names": JOINTS + [f"{side}_link6_{c}" for side in ("left", "right")
                                           for c in ("x", "y", "z", "qw", "qx", "qy", "qz")],
                        "groups": {"joint_pos": [0, 14, "rad; grippers 0 = closed .. 1 = open"],
                                   "tcp_pose": [14, 14, "m + quaternion wxyz, world frame"]}},
            "world": {"frame": "the task SOP's frame: origin on the table top, x right, y forward, z up",
                      "units": {"length": "m"}, "quaternion_order": "wxyz"},
            "watchdog_s": 0.5,                           # TODO: your controller's watchdog time (s)
        }

    def read(self) -> dict:
        """The measured state now. Fast and non-blocking: called every control period, and polled between motions.

        Returns {"q": [...], "proprio": [...], "fault": None or "text"}:
        - q: one value per entry of JOINTS (rad; grippers 0 = closed .. 1 = open);
        - proprio: the values named in info()["proprio"]["names"]: here q, then each hand's pose
          [x, y, z (m), qw, qx, qy, qz] in the world frame (link_pose());
        - fault: None while the robot can move. Any text (protective stop, controller error, e-stop) ends the episode;
          start it with "collision: " when the robot's motion caused it, "hardware: " otherwise.
        """
        raise NotImplementedError("TODO: read the joints and any fault from your controller")
        # e.g. q = self.arms["left"].joints() + [self.arms["left"].gripper()] + ...
        #      tcp = self.link_pose("left_link6") + self.link_pose("right_link6")
        #      return {"q": q, "proprio": q + tcp, "fault": None}

    def command(self, q_target) -> None:
        """Send joint targets and return at once (non-blocking).

        q_target: one value per entry of JOINTS (rad; grippers 0 = closed .. 1 = open), already clipped to the limits
        and checked for speed and the safe area by the service. It is called every 1 / control_hz s while the AI's motion
        runs; between calls the robot keeps the last target."""
        raise NotImplementedError("TODO: send the joint targets to your controller")

    def hold(self) -> None:
        """Stop and keep the current position (end of a motion, Pause, end of the episode)."""
        raise NotImplementedError("TODO: stop the robot where it is")

    def heartbeat(self) -> None:
        """Called at 10 Hz whatever happens: the service is alive. Feed the controller's watchdog here."""
        raise NotImplementedError("TODO: feed your controller's watchdog")

    def images(self, names: list) -> dict:
        """{name: image} for each camera in names: the latest frame, uint8 RGB (height, width, 3). The AI's cameras at
        the resolution given in info(); names may also include the judges' cameras (witness_cameras)."""
        raise NotImplementedError("TODO: return the latest frame of each camera")

    def link_pose(self, link: str) -> list:
        """Measured pose of a link in the world frame: [x, y, z (m), qw, qx, qy, qz]. Called for the links the wrist
        cameras are mounted on (here left_link6 and right_link6)."""
        raise NotImplementedError("TODO: the link's pose, from your controller or your kinematics")

    def close(self) -> None:
        """Release the robot and the cameras (the service is stopping)."""

    # Optional (see driver.py): fk(q) and ik(link, pose, seed) give the AI POST /kinematics; with fk(), a "workspace"
    # box in info() makes the service refuse any motion that leaves it.
