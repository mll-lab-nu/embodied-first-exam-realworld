"""Skeleton of a lab's driver: copy it, replace every TODO with calls to your robot's SDK and cameras.

Run the service with it from the repository root:
  PYTHONPATH=robot_service:examples python3 robot_service/service.py --driver my_driver:MyArm \
    --driver-args '{"robot_ip": "192.168.1.10"}' --task tasks/robodojo/robodojo-cover-blocks-real/service.json \
    --trial T-0001 --data /data/trials --console-token <token>

The full contract (units, timing, every key of info()) is in robot_service/driver.py; a runnable driver without
hardware is robot_service/fake_driver.py; a complete two-arm driver is testbed/mujoco_cover_blocks/driver.py.
"""
from driver import Driver

# The action vector, in order. This skeleton fits the example task (two arms, as in
# tasks/robodojo/robodojo-cover-blocks-real): left arm 6 joints + gripper, then right arm 6 joints + gripper.
JOINTS = [f"{side}_{j}" for side in ("left", "right") for j in [f"joint{i}" for i in range(1, 7)] + ["gripper"]]
K = [[600, 0, 320], [0, 600, 240], [0, 0, 1]]   # TODO: each camera's own intrinsics


class MyArm(Driver):
    def __init__(self, robot_ip: str):
        self.arms = ...       # TODO: connect to both arms' controllers, e.g. my_sdk.Arm(robot_ip, side)
        self.cams = ...       # TODO: open the cameras, e.g. {"cam_head": Camera(serial=...), ...}
        # TODO: enable the controller's own watchdog: stop the arms if no command and no heartbeat for 0.5 s
        # Methods may be called from several threads at once (control loop, recorder, console): use a lock per device
        # if your SDK is not thread-safe, and never let read()/command() wait for images().

    def info(self):
        return {
            "robot": "my-arm",
            "control_hz": 25,
            "joints": [{"name": n, "lo": lo, "hi": hi, "vmax": v} for n, lo, hi, v in zip(
                JOINTS, ([-3.1] * 6 + [0.0]) * 2, ([3.1] * 6 + [1.0]) * 2, ([1.5] * 6 + [2.0]) * 2)],   # TODO: safe ranges
            "action_units": "rad; grippers 0 = closed .. 1 = open",
            "home": ([0.0] * 6 + [1.0]) * 2,                                           # TODO: your start pose
            "cameras": {   # cameras the AI may see, calibrated in the task SOP's coordinate frame
                # TODO: your calibration. Static camera: world -> camera (3x4). Wrist camera: link -> camera (3x4).
                "cam_head": {"resolution": [640, 480], "intrinsic_cv": K,
                             "mount": {"type": "static", "extrinsic_cv": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]}},
                "cam_left_wrist": {"resolution": [640, 480], "intrinsic_cv": K,
                                   "mount": {"type": "link", "link": "left_link6",
                                             "extrinsic_cv": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]}},
                "cam_right_wrist": {"resolution": [640, 480], "intrinsic_cv": K,
                                    "mount": {"type": "link", "link": "right_link6",
                                              "extrinsic_cv": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]}},
            },
            "witness_cameras": ["w_top", "w_front"],      # recorded for the judges, never shown to the AI
            # what read()["proprio"] holds; this task requires `tcp_pose` (service.json "required_proprio")
            "proprio": {"names": JOINTS + [f"{side}_link6_{c}" for side in ("left", "right") for c in "x y z qw qx qy qz".split()],
                        "groups": {"joint_pos": [0, 14, "rad"], "tcp_pose": [14, 14, "m + quaternion wxyz, world frame"]}},
            "world": {"frame": "the task SOP's frame: origin on the table top, x right, y forward, z up",
                      "units": {"length": "m"}, "quaternion_order": "wxyz"},
            "watchdog_s": 0.5,
        }

    def read(self):
        q = ...               # TODO: measured joints of both arms, same order as JOINTS (a list of 14 floats)
        fault = None          # TODO: "collision" if the controller reports one, "hardware" for any other fault
        tcp = self.link_pose("left_link6") + self.link_pose("right_link6")
        return {"q": q, "proprio": q + tcp, "fault": fault}

    def command(self, q_target):
        ...                   # TODO: send joint targets, non-blocking (already clipped and checked by the service)

    def hold(self):
        ...                   # TODO: stop and hold the current position

    def heartbeat(self):
        ...                   # TODO: feed the controller's watchdog

    def images(self, names):
        return {n: ... for n in names}   # TODO: one RGB uint8 (H, W, 3) frame per camera, captured now

    def link_pose(self, link):
        ...                   # TODO: [x, y, z, qw, qx, qy, qz] of left_link6 / right_link6 in the world frame (a list)

    def close(self):
        ...                   # TODO: release the arms and the cameras
