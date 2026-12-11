#!/usr/bin/env python3
"""make_adapter.py OUT_DIR [BORE_MM]: printable brush adapter for the I2RT YAM's linear 4310 gripper (STL, millimetres) + a
dimensioned sketch. A 20 x 24 x 30 mm block (the fingers close on the two 24 x 30 faces, 20 mm apart), a through-bore along the
30 mm axis for the brush handle (default 8.2 mm = an 8 mm handle + 0.2 mm), glued in. The block's centre sits at the YAM's TCP
(fingertip centre, 130 mm below the gripper's mounting face); the brush (190 mm handle + 30 mm tuft, used whole) is glued with
its handle end 40 mm above the block's top face, so that 150 mm of brush (30 mm tuft + 120 mm handle) sticks out below the
block and the tip lies 295 mm below the mounting face, as in the simulation."""
import math, os, struct, sys
import numpy as np

out = sys.argv[1]; bore = float(sys.argv[2]) if len(sys.argv) > 2 else 8.2
os.makedirs(out, exist_ok=True)
W, D, H, r = 20.0, 24.0, 30.0, bore / 2         # W: between the finger faces; H: along the brush
TCP, TIP, TOP = 130.0, 295.0, 75.0               # below the mounting face: block centre, brush tip, handle end
below = TIP - TCP - H / 2                         # brush length below the block (150)
corner = [math.atan2(sy * D / 2, sx * W / 2) for sx in (1, -1) for sy in (1, -1)]
ang = np.unique(np.round(np.r_[np.linspace(-math.pi, math.pi, 97)[:-1], corner], 12))


def rect_pt(t):
    c, s = math.cos(t), math.sin(t)
    k = min((W / 2) / abs(c) if abs(c) > 1e-12 else 1e9, (D / 2) / abs(s) if abs(s) > 1e-12 else 1e9)
    return np.array([c * k, s * k])


P = [rect_pt(t) for t in ang]; C = [np.array([r * math.cos(t), r * math.sin(t)]) for t in ang]
tris = []


def tri(a, b, c, want):
    n = np.cross(b - a, c - a)
    if np.dot(n, want) < 0:
        b, c = c, b; n = -n
    tris.append((n / (np.linalg.norm(n) + 1e-12), a, b, c))


N = len(ang)
for i in range(N):
    j = (i + 1) % N
    for z, sgn in ((0.0, -1), (H, 1)):
        a, b, c, d = (np.r_[C[i], z], np.r_[C[j], z], np.r_[P[j], z], np.r_[P[i], z])
        tri(a, b, c, np.array([0, 0, sgn])); tri(a, c, d, np.array([0, 0, sgn]))
    po = np.r_[(P[i] + P[j]) / 2, 0]
    tri(np.r_[P[i], 0], np.r_[P[j], 0], np.r_[P[j], H], po); tri(np.r_[P[i], 0], np.r_[P[j], H], np.r_[P[i], H], po)
    ci = -np.r_[(C[i] + C[j]) / 2, 0]
    tri(np.r_[C[i], 0], np.r_[C[j], 0], np.r_[C[j], H], ci); tri(np.r_[C[i], 0], np.r_[C[j], H], np.r_[C[i], H], ci)
name = f"brush_adapter_yam_bore{bore:g}mm.stl"
with open(os.path.join(out, name), "wb") as f:
    f.write(b"RoboPaint brush adapter, mm".ljust(80, b" ")); f.write(struct.pack("<I", len(tris)))
    for n, a, b, c in tris:
        f.write(struct.pack("<12fH", *n, *a, *b, *c, 0))
# volume check (closed, outward-oriented mesh): divergence theorem
vol = sum(np.dot(a, np.cross(b, c)) for _, a, b, c in tris) / 6
print(name, len(tris), "triangles, volume", round(vol, 1), "mm3, expected", round(W * D * H - math.pi * r * r * H, 1))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 7.2), dpi=150, gridspec_kw={"width_ratios": [1.25, 1]})
# front view: flange at y = 0, down = negative
a1.add_patch(Rectangle((-W / 2, -(TCP + H / 2)), W, H, color="#9fb3c8"))
a1.add_patch(Rectangle((-r, -(TCP + H / 2)), 2 * r, H, color="#e9eef3"))
a1.add_patch(Rectangle((-r + 0.6, -(TIP - 30)), 2 * r - 1.2, (TIP - 30) - TOP, color="#b08a5a"))
a1.add_patch(Polygon([[-4.5, -(TIP - 30)], [4.5, -(TIP - 30)], [0, -TIP]], color="#333333"))
for sx in (-1, 1):
    a1.add_patch(Rectangle((W / 2 if sx > 0 else -W / 2 - 6, -(TCP + 12)), 6, 24, color="#c9c9c9"))
a1.plot([-40, 40], [0, 0], color="0.3", lw=2); a1.text(0, 4, "YAM gripper mounting face", ha="center", fontsize=9)
def dim(ax, x, y0, y1, txt, side=1):
    ax.annotate("", xy=(x, y0), xytext=(x, y1), arrowprops=dict(arrowstyle="<->", lw=0.8, color="0.2"))
    ax.text(x + side * 2, (y0 + y1) / 2, txt, fontsize=8.5, va="center", ha="left" if side > 0 else "right")
dim(a1, 30, 0, -TCP, "130 (YAM TCP =\nfinger centre = block centre)")
dim(a1, -30, 0, -TIP, "295\nbrush tip", side=-1)
dim(a1, -12, 0, -TOP, "75 handle end", side=-1)
dim(a1, 22, -(TCP - H / 2), -(TCP + H / 2), "30")
dim(a1, 20, -(TCP + H / 2), -TIP, f"{below:.0f} below block\n(30 tuft + {below - 30:.0f} handle)")
a1.annotate("", xy=(-W / 2, -(TCP + H / 2) - 6), xytext=(W / 2, -(TCP + H / 2) - 6), arrowprops=dict(arrowstyle="<->", lw=0.8))
a1.text(-W / 2 - 2, -(TCP + H / 2) - 17, "20 (finger faces)", ha="right", fontsize=8.5)
a1.text(-W / 2 - 8, -(TCP - 2), "finger", fontsize=8, ha="right")
a1.set_xlim(-80, 80); a1.set_ylim(-305, 12); a1.set_aspect("equal"); a1.axis("off"); a1.set_title("Front view (mm)", fontsize=11)
a2.add_patch(Rectangle((-W / 2, -D / 2), W, D, color="#9fb3c8")); a2.add_patch(Circle((0, 0), r, color="white"))
a2.annotate("", xy=(-W / 2, -D / 2 - 4), xytext=(W / 2, -D / 2 - 4), arrowprops=dict(arrowstyle="<->", lw=0.8)); a2.text(0, -D / 2 - 7.5, "20", ha="center", fontsize=9)
a2.annotate("", xy=(W / 2 + 4, -D / 2), xytext=(W / 2 + 4, D / 2), arrowprops=dict(arrowstyle="<->", lw=0.8)); a2.text(W / 2 + 6, 0, "24", va="center", fontsize=9)
a2.text(0, D / 2 + 3, f"bore Ø {bore:g} through (handle Ø + 0.2)", ha="center", fontsize=9)
for sx in (-1, 1):
    a2.add_patch(Rectangle((sx * W / 2 - (5 if sx > 0 else -0) - (0 if sx > 0 else 5) + (5 if sx > 0 else 0), -9), 5 * 0 + 4, 18, color="#c9c9c9"))
a2.text(0, -D / 2 - 15, "fingers close on the two 24 x 30 faces", ha="center", fontsize=8.5)
notes = ("Print: PLA, bore vertical; 0.4 mm nozzle, 0.2 mm layers,\n"
         "3 walls, 4 top and bottom layers, 5 % gyroid infill.\n"
         "Weigh it: 5–7 g (the simulation models 6 g).\n"
         "Brush: used whole (220 mm); glue (epoxy) with the handle\n"
         "end 40 mm above the top face, brush axis = bore axis.\n"
         "Mark the top edge of one finger face; seat the block\n"
         "with the mark level with the fingertips every time.\n"
         "Other handle sizes: make_adapter.py OUT BORE_MM.")
a2.text(0, -40, notes, ha="center", va="top", fontsize=8.5, family="DejaVu Sans")
a2.set_xlim(-35, 35); a2.set_ylim(-80, 22); a2.set_aspect("equal"); a2.axis("off"); a2.set_title("Top view (mm)", fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(out, "brush_adapter_sketch.png")); fig.savefig(os.path.join(out, "brush_adapter_sketch.pdf"))
