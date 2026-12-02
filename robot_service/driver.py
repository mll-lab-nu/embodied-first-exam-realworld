"""The driver contract: the only code a lab writes to connect its robot to the robot service.

A lab fills in my_robot.py (a subclass of Driver with every method to write marked TODO); fake_driver.py is a working
example. `python3 robot_service/service.py --check` checks a driver against this contract.

The robot service (service.py) does everything else: the agent API on port 8000, step counting, limits, recording, the
operator console, messages, the trial buttons and the records. It talks to the robot only through these methods.

Conventions: SI units, radians, quaternions as [w, x, y, z], images as uint8 arrays (H, W, 3) RGB. The action vector is
the list of `joints` in info(), in that order (gripper commands included, as the task defines them).

Timing: the service calls command() once per control period (1 / control_hz) while an action chunk runs, and calls
hold() when it stops. Between calls the robot must keep the last target. The driver must stop the robot by itself if
command() and heartbeat() both stop arriving for longer than `watchdog_s` (the service crashed): that check belongs on
the robot side, not in the service.

Threads: the service calls these methods concurrently from several threads (the control loop, the heartbeat, the
camera recorder, the operator console). They must be thread-safe, and read() / command() / hold() / heartbeat() must
never wait for images() (a slow camera must not delay a control period): keep the latest camera frames in your own
capture threads, or guard the robot and the cameras with separate locks.
"""
from __future__ import annotations


class Driver:
    def info(self) -> dict:
        """Static description, read once at start:
        {
          "robot": "arx-x5-bimanual",
          "control_hz": 25,
          "joints": [{"name": "left_joint1", "lo": -3.1, "hi": 3.1, "vmax": 2.0}, ...],  # the action vector, in order
          "action_units": "rad; grippers 0 = closed .. 1 = open",   # optional, default "rad"
          "home": [0.0, ...],                                   # start pose, one value per joint
          "cameras": {                                          # cameras the AGENT may see
            "cam_head": {"resolution": [640, 480], "intrinsic_cv": [[fx, 0, cx], [0, fy, cy], [0, 0, 1]],
                         "mount": {"type": "static", "extrinsic_cv": [[...], [...], [...]]}},   # world -> camera, 3x4
            "cam_left_wrist": {..., "mount": {"type": "link", "link": "left_link6", "extrinsic_cv": [...]}},  # link -> camera
          },
          "witness_cameras": ["w_top", "w_front"],             # recorded for the judges and the console, never the agent
          "proprio": {"names": [...], "groups": {"joint_pos": [0, 14, "rad"], "tcp_pose": [14, 14, "m + wxyz"], ...}},
                    # what read()["proprio"] holds: one name per value; each group is [first column, number of columns(,
                    # unit)]. /spec serves it as proprio_layout and proprio_groups; it is recorded in proprio.csv.
                    # A task's service.json may list "required_proprio": ["tcp_pose", ...]: the service refuses
                    # to start if a named group is missing.
          "world": {"frame": "...", "units": {"length": "m"}, "quaternion_order": "wxyz"},
          "kinematics_links": ["left_link6", "right_link6"],   # optional: links fk()/ik() handle
          "workspace": {"left_link6": {"x": [lo, hi], "y": [lo, hi], "z": [lo, hi]}, ...},   # optional, checked with fk()
                    # on every control step; requires fk(), and fk(home) must return every link named here
          "watchdog_s": 0.5,
        }"""
        raise NotImplementedError

    def read(self) -> dict:
        """Measured state now: {"q": [...joint values, same order as joints...], "proprio": [...per info()['proprio']...],
        "fault": None or "text"}. Fast and non-blocking: called every control period and polled between motions.
        `fault` is None while the robot can move. Any other value (protective stop, controller error, e-stop) ends the
        episode (reason "fault", the text as its detail), during a motion or between requests; start the text with who caused it if the
        controller knows: "collision: ..." (the agent's motion) or "hardware: ..." (infrastructure: recorded as an
        infra error)."""
        raise NotImplementedError

    def command(self, q_target) -> None:
        """Set the joint targets for this control period (non-blocking). The service has already clipped them to the
        limits and checked the speed and the workspace."""
        raise NotImplementedError

    def hold(self) -> None:
        """Stop and keep the current position."""
        raise NotImplementedError

    def heartbeat(self) -> None:
        """Called at 10 Hz whatever happens: the service is alive (see watchdog_s)."""

    def images(self, names: list) -> dict:
        """{name: uint8 (H, W, 3)} for agent cameras or witness cameras, captured now."""
        raise NotImplementedError

    def link_pose(self, link: str):
        """Measured pose of a link in the world frame, [x, y, z, qw, qx, qy, qz] (for wrist-camera extrinsics)."""
        raise NotImplementedError

    def fk(self, q) -> dict:
        """Optional: {link: [x, y, z, qw, qx, qy, qz]} for joint vector q. Enables /kinematics and the workspace check
        (required when info() has a workspace). An exception here during a motion ends the episode as a fault; from
        /kinematics it is answered 500 and the episode goes on."""
        raise NotImplementedError

    def ik(self, link: str, pose, seed):
        """Optional: joint vector reaching pose for link (seed = current q), or None."""
        raise NotImplementedError

    def check_scene(self) -> tuple:
        """Optional: (ok, detail) — does the scene match the initial condition (e.g. from fiducials)? Default: the
        operator's "reset done" is the check."""
        return True, "operator confirmed"

    def judge(self) -> dict | None:
        """Optional automatic checker. Real robots return None (the judges score the recordings). A simulated test rig
        may return {"success": bool, "detail": ...} to check the pipeline end to end."""
        return None

    def close(self) -> None:
        """Release the robot."""
