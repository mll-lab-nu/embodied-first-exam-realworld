#!/usr/bin/env python3
"""make_adapter.py OUT_DIR [BORE_MM]: printable brush adapter for the stock Franka Hand (STL, millimetres) + a dimensioned sketch.
A 30 x 20 x 40 mm block (the fingers close on the two 20 x 40 faces, 30 mm apart), a through-bore along the 40 mm axis for the
brush handle (default 8.2 mm = an 8 mm handle + 0.2 mm), glued in. The block's centre sits at the Hand's default TCP (fingertip
centre, 103.4 mm below the flange); the brush tip then lies 180 mm below the flange (as in the simulator) when 56.6 mm of brush
(30 mm tuft + 26.6 mm handle) sticks out below the block: cut the handle so the brush measures 96.6 mm from tip to cut end and
glue it flush with the block's top face."""
import math, os, struct, sys
import numpy as np

out = sys.argv[1]; bore = float(sys.argv[2]) if len(sys.argv) > 2 else 8.2
os.makedirs(out, exist_ok=True)
W, D, H, r = 30.0, 20.0, 40.0, bore / 2
TCP, TIP = 103.4, 180.0
below = TIP - TCP - H / 2                         # brush length below the block (56.6)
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
name = f"brush_adapter_franka_hand_bore{bore:g}mm.stl"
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
a1.add_patch(Rectangle((-r + 0.6, -(TIP - 30)), 2 * r - 1.2, (TIP - 30) - (TCP - H / 2), color="#b08a5a"))
a1.add_patch(Polygon([[-4.5, -(TIP - 30)], [4.5, -(TIP - 30)], [0, -TIP]], color="#333333"))
for sx in (-1, 1):
    a1.add_patch(Rectangle((sx * (W / 2 + 6) - 6 * (sx < 0) * 0 - (6 if sx < 0 else 0), -(TCP + 9)), 6, 22, color="#c9c9c9"))
a1.plot([-40, 40], [0, 0], color="0.3", lw=2); a1.text(0, 4, "Franka flange", ha="center", fontsize=9)
def dim(ax, x, y0, y1, txt, side=1):
    ax.annotate("", xy=(x, y0), xytext=(x, y1), arrowprops=dict(arrowstyle="<->", lw=0.8, color="0.2"))
    ax.text(x + side * 2, (y0 + y1) / 2, txt, fontsize=8.5, va="center", ha="left" if side > 0 else "right")
dim(a1, 30, 0, -TCP, "103.4 (Hand TCP =\nfinger centre = block centre)")
dim(a1, -30, 0, -TIP, "180 brush tip", side=-1)
dim(a1, 20, -(TCP - H / 2), -(TCP + H / 2), "40")
dim(a1, 20, -(TCP + H / 2), -TIP, f"{below:.1f} below block\n(30 tuft + {below - 30:.1f} handle)")
a1.annotate("", xy=(-W / 2, -(TCP + H / 2) - 6), xytext=(W / 2, -(TCP + H / 2) - 6), arrowprops=dict(arrowstyle="<->", lw=0.8))
a1.text(0, -(TCP + H / 2) - 10, "30 (finger faces)", ha="center", fontsize=8.5)
a1.text(-W / 2 - 13, -(TCP - 2), "finger", fontsize=8, ha="right")
a1.set_xlim(-75, 75); a1.set_ylim(-195, 10); a1.set_aspect("equal"); a1.axis("off"); a1.set_title("Front view (mm)", fontsize=11)
a2.add_patch(Rectangle((-W / 2, -D / 2), W, D, color="#9fb3c8")); a2.add_patch(Circle((0, 0), r, color="white"))
a2.annotate("", xy=(-W / 2, -D / 2 - 4), xytext=(W / 2, -D / 2 - 4), arrowprops=dict(arrowstyle="<->", lw=0.8)); a2.text(0, -D / 2 - 7.5, "30", ha="center", fontsize=9)
a2.annotate("", xy=(W / 2 + 4, -D / 2), xytext=(W / 2 + 4, D / 2), arrowprops=dict(arrowstyle="<->", lw=0.8)); a2.text(W / 2 + 6, 0, "20", va="center", fontsize=9)
a2.text(0, D / 2 + 3, f"bore Ø {bore:g} through (handle Ø + 0.2)", ha="center", fontsize=9)
for sx in (-1, 1):
    a2.add_patch(Rectangle((sx * W / 2 - (5 if sx > 0 else -0) - (0 if sx > 0 else 5) + (5 if sx > 0 else 0), -9), 5 * 0 + 4, 18, color="#c9c9c9"))
a2.text(0, -D / 2 - 15, "fingers close on the two 20 x 40 faces", ha="center", fontsize=8.5)
notes = ("Print: PLA or PETG, 100 % infill, bore vertical.\n"
         "Brush: cut the handle so tip-to-cut-end = 96.6 mm;\n"
         "glue (epoxy) flush with the top face, brush axis = bore axis.\n"
         "Mark the top edge of one finger face; seat the block\n"
         "with the mark level with the fingertips every time.\n"
         "Other handle sizes: make_adapter.py OUT BORE_MM.")
a2.text(0, -40, notes, ha="center", va="top", fontsize=8.5, family="DejaVu Sans")
a2.set_xlim(-35, 35); a2.set_ylim(-80, 22); a2.set_aspect("equal"); a2.axis("off"); a2.set_title("Top view (mm)", fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(out, "brush_adapter_sketch.png")); fig.savefig(os.path.join(out, "brush_adapter_sketch.pdf"))
