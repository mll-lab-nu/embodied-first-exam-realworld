"""MJCF for the cover_blocks real2sim rig, built in code (primitives only).

World frame = the task world frame: scene frame S shifted up by the table height (table top at z = 0.765), x right,
y forward (away from the arm bases), z up. Arms: two 6-DoF arms approximating the ARX X5, bases at (-/+0.3, -0.45,
0.765) facing +y. At q = 0 the upper arm points up and the forearm and tool point forward (+y); link6 is the wrist
flange and its frame equals the world axes at q = 0 (tool axis = local +y, finger closing axis = local x).
"""
from __future__ import annotations

import csv
import math
import os

import numpy as np

TABLE_Z = 0.765
TABLE_X, TABLE_Y = (-0.7, 0.7), (-0.6, 0.5)
BASES = {"left": (-0.3, -0.45), "right": (0.3, -0.45)}
SHOULDER_H, L_UPPER, L_FORE, L_WRIST5, L_WRIST6 = 0.12, 0.27, 0.23, 0.05, 0.04   # link6 is 0.59 m from the shoulder
FINGER_MAX = 0.04            # per finger travel (m): command 1 -> 80 mm opening
PAD_FROM, PAD_TO = 0.05, 0.10   # finger pad span along the tool axis, measured from the link6 flange
BLOCK_HALF = 0.0125
CUP_H, CUP_R_RIM, CUP_R_TOP, CUP_WALL, CUP_SEGMENTS = 0.072, 0.036, 0.027, 0.004, 24
CUP_MASS = 0.10
SLOTS_X = {"L": -0.200, "M": 0.0, "R": 0.200}
BLOCK_Y, CUP_Y = -0.130, -0.2301
COLOURS = {"red": "0.85 0.08 0.08 1", "green": "0.10 0.65 0.20 1", "blue": "0.10 0.25 0.85 1"}
ARM_JOINTS = [f"{a}_joint{i}" for a in ("left", "right") for i in range(1, 7)]
JOINT_RANGE = [(-2.6, 2.6), (-0.6, 2.9), (-1.2, 2.9), (-1.9, 1.9), (-1.6, 1.6), (-3.1, 3.1)]   # per joint 1..6
_FNAME = {"R": "red", "G": "green", "B": "blue"}
IC_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ic_table.csv")
_TASK_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "../../tasks/robodojo/robodojo-cover-blocks-real/files/ic_table.csv")
_FALLBACK = {"IC-01": "R-B-G", "IC-02": "G-R-B", "IC-03": "R-G-B", "IC-04": "B-R-G", "IC-05": "B-G-R",
             "IC-06": "G-B-R", "IC-07": "R-B-G", "IC-08": "G-R-B", "IC-09": "R-G-B", "IC-10": "B-G-R"}


def colour_order(ic: str) -> list:
    """['red', 'blue', 'green'] = colours in slots L, M, R for this IC (from ic_table.csv when present)."""
    for path in (IC_CSV, _TASK_CSV):
        if os.path.exists(path):
            with open(path, newline="") as f:
                for row in csv.DictReader(f):
                    if row["ic"] == ic:
                        return [_FNAME[c] for c in row["colour_order_LMR"].split("-")]
    if ic not in _FALLBACK:
        raise ValueError(f"unknown IC {ic!r}")
    return [_FNAME[c] for c in _FALLBACK[ic].split("-")]


def initial_layout(ic: str) -> dict:
    """{body: (x, y, z)} world positions at the IC (blocks: centre; cups: rim centre on the table)."""
    out = {}
    for slot, colour in zip("LMR", colour_order(ic)):
        out[f"block_{colour}"] = (SLOTS_X[slot], BLOCK_Y, TABLE_Z + BLOCK_HALF)
    for k, slot in enumerate("LMR"):
        out[f"cup{k}"] = (SLOTS_X[slot], CUP_Y, TABLE_Z)
    return out


def _f(v):
    return " ".join(f"{x:.6g}" for x in v)


def _quat_zy(theta, tilt):
    """Quaternion of R = Rz(theta) @ Rx(tilt) as 'w x y z'."""
    a = np.array([math.cos(theta / 2), 0, 0, math.sin(theta / 2)])
    b = np.array([math.cos(tilt / 2), math.sin(tilt / 2), 0, 0])
    w1, x1, y1, z1 = a
    w2, x2, y2, z2 = b
    return _f([w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2, w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
               w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2])


def _cup(name, pos):
    """Mouth-down hollow cup: a cone of 24 wall boxes (rim r 36 mm at the table, r 27 mm at the top) + a top disk."""
    slant = math.atan2(CUP_R_RIM - CUP_R_TOP, CUP_H)
    r_mid = (CUP_R_RIM + CUP_R_TOP) / 2 - CUP_WALL / 2
    half_w = math.pi * (CUP_R_RIM - CUP_WALL / 2) / CUP_SEGMENTS + 0.0005
    half_len = (CUP_H - 0.003) / 2 / math.cos(slant)
    m_wall = CUP_MASS * 0.84 / CUP_SEGMENTS
    g = []
    for k in range(CUP_SEGMENTS):
        th = 2 * math.pi * k / CUP_SEGMENTS
        # box local axes: x tangential, y radial (outward), z along the slant; tilt the top inwards
        p = (r_mid * math.cos(th), r_mid * math.sin(th), (CUP_H - 0.003) / 2)
        g.append(f'<geom class="cup" type="box" size="{half_w:.5f} {CUP_WALL / 2} {half_len:.5f}" pos="{_f(p)}" '
                 f'quat="{_quat_zy(th - math.pi / 2, slant)}" mass="{m_wall:.5f}"/>')
    g.append(f'<geom class="cup" type="cylinder" size="{CUP_R_TOP:.4f} 0.0025" pos="0 0 {CUP_H - 0.0025}" '
             f'mass="{CUP_MASS * 0.16:.4f}"/>')
    return (f'<body name="{name}" pos="{_f(pos)}"><freejoint name="{name}_free"/>'
            + "".join(g) + "</body>")


def _arm(side):
    bx, by = BASES[side]
    s = side
    r = JOINT_RANGE
    j = lambda i, axis: (f'<joint name="{s}_joint{i}" axis="{axis}" range="{r[i - 1][0]} {r[i - 1][1]}" '
                         f'class="{"big" if i <= 3 else "small"}"/>')
    fingers = ""
    for k, sgn in (("a", -1), ("b", 1)):
        fingers += (f'<body name="{s}_finger_{k}" pos="0 0 0"><joint name="{s}_finger_{k}" type="slide" '
                    f'axis="{sgn} 0 0" range="0 {FINGER_MAX}" class="finger"/>'
                    f'<geom class="pad" type="box" size="0.005 {(PAD_TO - PAD_FROM) / 2} 0.012" '
                    f'pos="{sgn * 0.005} {(PAD_FROM + PAD_TO) / 2} 0" mass="0.03"/>'
                    f'</body>')
    return f"""
<body name="{s}_base" pos="{bx} {by} {TABLE_Z}">
 <geom class="vis" type="cylinder" size="0.06 0.03" pos="0 0 0.03" rgba="0.15 0.15 0.17 1"/>
 <body name="{s}_link1" pos="0 0 0.06" gravcomp="1">{j(1, "0 0 1")}
  <geom class="arm" type="cylinder" size="0.045 0.03" pos="0 0 0.03" mass="0.5"/>
  <body name="{s}_link2" pos="0 0 {SHOULDER_H - 0.06}" gravcomp="1">{j(2, "-1 0 0")}
   <geom class="arm" type="capsule" fromto="0 0 0 0 0 {L_UPPER}" size="0.03" mass="0.6"/>
   <body name="{s}_link3" pos="0 0 {L_UPPER}" gravcomp="1">{j(3, "-1 0 0")}
    <geom class="arm" type="capsule" fromto="0 0 0 0 {L_FORE} 0" size="0.025" mass="0.5"/>
    <body name="{s}_link4" pos="0 {L_FORE} 0" gravcomp="1">{j(4, "-1 0 0")}
     <geom class="arm" type="capsule" fromto="0 0 0 0 {L_WRIST5} 0" size="0.022" mass="0.25"/>
     <body name="{s}_link5" pos="0 {L_WRIST5} 0" gravcomp="1">{j(5, "0 0 1")}
      <geom class="arm" type="cylinder" size="0.022 0.02" pos="0 0.02 0" euler="1.5708 0 0" mass="0.2"/>
      <body name="{s}_link6" pos="0 {L_WRIST6} 0" gravcomp="1">{j(6, "0 1 0")}
       <geom class="arm" type="box" size="0.05 0.022 0.025" pos="0 0.025 0" mass="0.3"/>
       <geom class="vis" type="box" size="0.02 0.012 0.012" pos="0 0.02 0.043" rgba="0.1 0.1 0.1 1"/>
       <camera name="cam_{s}_wrist" pos="0 0.03 0.056" xyaxes="1 0 0 0 0.423 0.906" fovy="65"/>
       {fingers}
      </body></body></body></body></body></body></body>"""


def build_mjcf(ic: str = "IC-01", head_pitch_deg: float = 30.0, head_fovy_deg: float = 68.0) -> str:
    """head_fovy 68 deg = Gemini 335L colour VFOV; wrist 65 deg ~ Gemini 305."""
    hp = math.radians(head_pitch_deg)
    lay = initial_layout(ic)
    blocks = "".join(
        f'<body name="{n}" pos="{_f(p)}"><freejoint name="{n}_free"/><geom class="block" type="box" '
        f'size="{BLOCK_HALF} {BLOCK_HALF} {BLOCK_HALF}" rgba="{COLOURS[n[6:]]}"/></body>'
        for n, p in lay.items() if n.startswith("block"))
    cups = "".join(_cup(n, p) for n, p in lay.items() if n.startswith("cup"))
    tx, ty = (TABLE_X[1] - TABLE_X[0]) / 2, (TABLE_Y[1] - TABLE_Y[0]) / 2
    tcx, tcy = sum(TABLE_X) / 2, sum(TABLE_Y) / 2
    legs = "".join(f'<geom class="vis" type="box" size="0.03 0.03 {(TABLE_Z - 0.03) / 2}" '
                   f'pos="{tcx + sx * (tx - 0.05)} {tcy + sy * (ty - 0.05)} {(TABLE_Z - 0.03) / 2}" rgba="0.5 0.5 0.5 1"/>'
                   for sx in (-1, 1) for sy in (-1, 1))
    acts = ""
    for s in ("left", "right"):
        for i in range(1, 7):
            kp, kv = (400, 40) if i <= 3 else (120, 12)
            fr = 60 if i <= 3 else 20
            acts += (f'<position name="{s}_joint{i}" joint="{s}_joint{i}" kp="{kp}" kv="{kv}" '
                     f'forcerange="-{fr} {fr}" ctrlrange="{JOINT_RANGE[i - 1][0]} {JOINT_RANGE[i - 1][1]}"/>')
        for k in "ab":
            acts += (f'<position name="{s}_finger_{k}" joint="{s}_finger_{k}" kp="800" kv="8" forcerange="-15 15" '
                     f'ctrlrange="0 {FINGER_MAX}"/>')
    return f"""<mujoco model="cover_blocks_rig">
<compiler angle="radian" autolimits="true"/>
<option timestep="0.002" integrator="implicitfast" cone="elliptic" impratio="10"/>
<visual><global offwidth="960" offheight="540"/><quality shadowsize="2048"/>
 <headlight ambient="0.35 0.35 0.35" diffuse="0.35 0.35 0.35" specular="0 0 0"/></visual>
<asset><texture name="grid" type="2d" builtin="checker" width="256" height="256" rgb1="0.35 0.35 0.38" rgb2="0.3 0.3 0.33"/>
 <material name="floor" texture="grid" texrepeat="8 8"/></asset>
<default>
 <joint damping="0.5"/>
 <default class="big"><joint armature="0.05" damping="1"/></default>
 <default class="small"><joint armature="0.02" damping="0.3"/></default>
 <default class="finger"><joint armature="0.01" damping="1"/></default>
 <default class="vis"><geom contype="0" conaffinity="0" group="1" mass="0"/></default>
 <default class="arm"><geom contype="2" conaffinity="1" rgba="0.18 0.18 0.2 1"/></default>
 <default class="pad"><geom contype="2" conaffinity="1" condim="4" friction="1.5 0.02 0.002" rgba="0.3 0.3 0.32 1"
   solref="0.01 1" solimp="0.95 0.99 0.001"/></default>
 <default class="cup"><geom condim="4" friction="1.0 0.01 0.001" rgba="0.95 0.78 0.08 1"/></default>
 <default class="block"><geom condim="4" friction="0.8 0.01 0.001" mass="0.123"/></default>
</default>
<worldbody>
 <light name="key" pos="0 -0.2 2.6" dir="0 0.1 -1" diffuse="0.55 0.55 0.55" castshadow="true"/>
 <light name="fill" pos="0.8 0.8 2.2" dir="-0.3 -0.4 -1" diffuse="0.25 0.25 0.25" castshadow="false"/>
 <geom name="floor" type="plane" size="3 3 0.1" material="floor" contype="0" conaffinity="0"/>
 <geom name="table" type="box" size="{tx} {ty} 0.015" pos="{tcx} {tcy} {TABLE_Z - 0.015}" rgba="0.93 0.93 0.92 1"
   friction="0.8 0.01 0.001"/>
 {legs}
 <camera name="cam_head" pos="0 -0.41 {TABLE_Z + 0.543}" xyaxes="1 0 0 0 {math.sin(hp):.7f} {math.cos(hp):.7f}" fovy="{head_fovy_deg}"/>
 <camera name="w_top" pos="0 -0.18 {TABLE_Z + 1.0}" xyaxes="1 0 0 0 1 0" fovy="52"/>
 <camera name="w_front" pos="0 0.48 {TABLE_Z + 0.08}" xyaxes="-1 0 0 0 0 1" fovy="40"/>
 {_arm("left")}{_arm("right")}
 {blocks}{cups}
</worldbody>
<actuator>{acts}</actuator>
</mujoco>"""


if __name__ == "__main__":
    import mujoco
    m = mujoco.MjModel.from_xml_string(build_mjcf("IC-01"))
    print("nq", m.nq, "nv", m.nv, "nu", m.nu, "ngeom", m.ngeom, "ncam", m.ncam)
