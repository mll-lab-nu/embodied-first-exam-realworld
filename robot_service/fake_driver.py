"""A fake robot for testing the service without hardware: 3 joints + a gripper that move toward their targets at most
at each joint's vmax, plain images. Also the shortest example of a driver."""
import threading, time
import numpy as np
from driver import Driver


class FakeArm(Driver):
    def __init__(self, hz=25):
        self.hz = hz; self.q = np.array([0.0, 0.5, 1.0, 1.0]); self.tgt = self.q.copy(); self.lk = threading.Lock()
        self.vmax = np.array([1.5, 1.5, 1.5, 3.0]); self.qd = np.zeros(4)
        self.last = time.time()
        threading.Thread(target=self._loop, daemon=True).start()

    def info(self):
        names = ["yaw", "shoulder", "elbow", "gripper"]
        K = [[300.0, 0, 160], [0, 300.0, 120], [0, 0, 1]]
        return {"robot": "fake-arm", "control_hz": self.hz, "home": [0.0, 0.5, 1.0, 1.0],
                "joints": [{"name": n, "lo": lo, "hi": hi, "vmax": v} for n, lo, hi, v in
                           zip(names, [-2, -0.5, 0, 0], [2, 1.5, 2.5, 1], self.vmax.tolist())],
                "cameras": {"top": {"resolution": [320, 240], "intrinsic_cv": K,
                                    "mount": {"type": "static", "extrinsic_cv": [[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, 1.5]]}}},
                "witness_cameras": ["witness"],
                "proprio": {"names": names + ["yaw_vel", "shoulder_vel", "elbow_vel", "gripper_vel"],
                            "groups": {"joint_pos": [0, 4], "joint_vel": [4, 4]}},
                "world": "x forward, y left, z up; robot base at the origin", "watchdog_s": 0.5}

    def _loop(self):
        t = time.time()
        while True:
            time.sleep(0.01); now = time.time(); dt, t = now - t, now
            with self.lk:
                if t - self.last > 0.5:
                    self.tgt = self.q.copy()                      # watchdog: hold
                step = np.clip(self.tgt - self.q, -self.vmax * dt, self.vmax * dt); self.q = self.q + step; self.qd = step / dt

    def read(self):
        with self.lk:
            return {"q": self.q.tolist(), "proprio": self.q.tolist() + self.qd.tolist(), "fault": None}

    def command(self, q):
        with self.lk:
            self.tgt = np.asarray(q, float); self.last = time.time()

    def hold(self):
        with self.lk:
            self.tgt = self.q.copy()

    def heartbeat(self):
        with self.lk:
            self.last = time.time()

    def images(self, names):
        v = int(127 + 100 * np.tanh(self.q[0]))
        return {n: np.full((240, 320, 3), (v, 80, 160) if n == "top" else (40, v, 40), np.uint8) for n in names}

    def link_pose(self, link):
        return [0, 0, 0, 1, 0, 0, 0]
