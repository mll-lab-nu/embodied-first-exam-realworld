"""A fake robot without hardware: the working example of a driver, laid out like my_robot.py.

Two arms of 6 joints and a gripper, with the cameras of the RoboDojo tasks. Each joint moves toward its target at its
speed limit, the hands' poses come from a toy model (fk() and ik() too), and the cameras return plain images. Try it:

    python3 robot_service/service.py --driver fake --check --task tasks/robodojo/robodojo-cover-blocks-real

Its constructor's arguments (--driver-args JSON): `hz`, the control rate (default 25), and `cameras`, the names of the
cameras the AI sees (default the RoboDojo ones), to serve another task's cameras: a name with "left_wrist" or
"right_wrist" in it is on that hand, any other is fixed, e.g.

    --driver-args '{"cameras": ["cam_top", "cam_left_wrist", "cam_right_wrist"]}'
"""
import threading, time
import numpy as np
from driver import Driver

SIDES = ("left", "right")
JOINTS = [f"{s}_{j}" for s in SIDES for j in ("joint1", "joint2", "joint3", "joint4", "joint5", "joint6", "gripper")]
LO = ([-3.1] * 6 + [0.0]) * 2                  # rad; grippers 0 = closed
HI = ([3.1] * 6 + [1.0]) * 2                   # rad; grippers 1 = open
VMAX = ([1.5] * 6 + [2.0]) * 2                 # rad/s; grippers: open to closed in 0.5 s
HOME = ([0.0] * 6 + [1.0]) * 2
WITNESS = ("w_top", "w_front")                 # the judges' cameras
K = [[500.0, 0.0, 320.0], [0.0, 500.0, 240.0], [0.0, 0.0, 1.0]]   # intrinsics of every fake camera (640 x 480)


def look_down(x, y, z, pitch_deg):
    """world -> camera (3x4, OpenCV axes: x right, y down, z forward) of a camera at (x, y, z) m, facing +y, pitched down."""
    s, c = np.sin(np.radians(pitch_deg)), np.cos(np.radians(pitch_deg))
    R = np.array([[1.0, 0, 0], [0, -s, -c], [0, c, -s]])          # rows: the camera's x, y, z axes in the world
    return np.c_[R, -R @ [x, y, z]].round(6).tolist()


class FakeArm(Driver):
    def __init__(self, hz=25, cameras=("cam_head", "cam_left_wrist", "cam_right_wrist")):
        self.hz, self.lock, self.cameras = hz, threading.Lock(), list(cameras)
        self.q = np.array(HOME); self.target = self.q.copy(); self.alive = time.monotonic()
        threading.Thread(target=self._controller, daemon=True).start()

    def _controller(self):
        """The robot's own controller: moves toward the target; holds when command() and heartbeat() stop (watchdog)."""
        vmax, t = np.array(VMAX), time.monotonic()
        while True:
            time.sleep(0.005); now = time.monotonic(); dt, t = now - t, now
            with self.lock:
                if now - self.alive > 0.5:
                    self.target = self.q.copy()
                self.q = self.q + np.clip(self.target - self.q, -vmax * dt, vmax * dt)

    def info(self):
        wrist = lambda side: {"resolution": [640, 480], "intrinsic_cv": K, "mount": {
            "type": "link", "link": f"{side}_link6", "extrinsic_cv": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0.05]]}}
        tcp = [f"{s}_link6_{c}" for s in SIDES for c in ("x", "y", "z", "qw", "qx", "qy", "qz")]
        return {
            "robot": "fake-two-arm",
            "control_hz": self.hz,
            "joints": [{"name": n, "lo": lo, "hi": hi, "vmax": v} for n, lo, hi, v in zip(JOINTS, LO, HI, VMAX)],
            "action_units": "rad; grippers 0 = closed .. 1 = open",
            "home": HOME,
            "cameras": {c: wrist("left") if "left_wrist" in c else wrist("right") if "right_wrist" in c else
                        {"resolution": [640, 480], "intrinsic_cv": K,
                         "mount": {"type": "static", "extrinsic_cv": look_down(0, -0.41, 0.543, 30)}} for c in self.cameras},
            "witness_cameras": list(WITNESS),
            "proprio": {"names": JOINTS + tcp, "groups": {"joint_pos": [0, 14, "rad; grippers 0 = closed .. 1 = open"],
                                                          "tcp_pose": [14, 14, "m + quaternion wxyz, world frame"]}},
            "world": {"frame": "origin on the table top; x right (from the left arm to the right arm), "
                               "y forward (away from the arms), z up", "units": {"length": "m"}, "quaternion_order": "wxyz"},
            "kinematics_links": ["left_link6", "right_link6"],
            "watchdog_s": 0.5,
        }

    def read(self):
        with self.lock:
            q = self.q.tolist()
        return {"q": q, "proprio": q + self._pose("left_link6", q) + self._pose("right_link6", q), "fault": None}

    def command(self, q_target):
        with self.lock:
            self.target = np.clip(np.asarray(q_target, float), LO, HI); self.alive = time.monotonic()

    def hold(self):
        with self.lock:
            self.target = self.q.copy()

    def heartbeat(self):
        with self.lock:
            self.alive = time.monotonic()

    def images(self, names):
        with self.lock:
            v = int(127 + 100 * np.tanh(self.q[0]))
        return {n: np.full((540, 960, 3) if n in WITNESS else (480, 640, 3), (v, 80, 160), np.uint8) for n in names}

    def link_pose(self, link):
        with self.lock:
            q = self.q.tolist()
        return self._pose(link, q)

    def fk(self, q):
        q = list(map(float, q))
        return {link: self._pose(link, q) for link in ("left_link6", "right_link6")}

    def ik(self, link, pose, seed):
        """The toy model inverted: joints 1, 2, 3 of that arm from the position (the orientation is always down)."""
        side = link.split("_")[0]; i = 0 if side == "left" else 7
        q = np.array(seed, float)
        q[i:i + 3] = [(pose[0] - (-0.3 if side == "left" else 0.3)) / 0.1, (pose[1] + 0.1) / 0.1, (pose[2] - 0.2) / 0.1]
        return q.tolist() if np.all(q >= np.array(LO) - 1e-9) and np.all(q <= np.array(HI) + 1e-9) else None

    @staticmethod
    def _pose(link, q):
        """Toy kinematics: the hand moves 0.1 m per rad of joints 1, 2, 3 along x, y, z, pointing down."""
        side = link.split("_")[0]; j = q[0:3] if side == "left" else q[7:10]
        return [(-0.3 if side == "left" else 0.3) + 0.1 * j[0], -0.1 + 0.1 * j[1], 0.2 + 0.1 * j[2], 0.0, 1.0, 0.0, 0.0]
