"""Circle fit to head.stl eye-hole rims (Woz 2026-11-24). Read-only on quack-sim meshes.
Frame: robot.xml head_assembly, mm. Eye axes along z; hole plane is x-y.
Slices the head mesh at several z through the front wall, keeps closed loops whose
centroid is within 20 mm of (10.34, +-40), and least-squares fits a circle (Kasa).
Usage: python3 rimfit.py <robot_dir>"""

import sys
import xml.etree.ElementTree as ET
import numpy as np
import trimesh

D = sys.argv[1]
root = ET.parse(f"{D}/robot.xml").getroot()
files = {m.get("name"): m.get("file") for m in root.iter("mesh")}


def f(s, d):
    return np.array([float(x) for x in (s or d).split()])


def R(q):
    w, x, y, z = q / np.linalg.norm(q)
    return np.array(
        [
            [1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
            [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
            [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)],
        ]
    )


ha = next(b for b in root.iter("body") if b.get("name") == "head_assembly")
g = next(g for g in ha.findall("geom") if g.get("mesh") == "head")
m = trimesh.load(f"{D}/{files['head']}", force="mesh")
V = (m.vertices @ R(f(g.get("quat"), "1 0 0 0")).T + f(g.get("pos"), "0 0 0")) * 1000
mesh = trimesh.Trimesh(V, m.faces, process=False)
print("head bbox z", V[:, 2].min().round(2), V[:, 2].max().round(2))


def fit(P):
    A = np.c_[2 * P[:, 0], 2 * P[:, 1], np.ones(len(P))]
    b = (P**2).sum(1)
    cx, cy, c = np.linalg.lstsq(A, b, rcond=None)[0]
    r = np.sqrt(c + cx * cx + cy * cy)
    d = np.hypot(P[:, 0] - cx, P[:, 1] - cy)
    return cx, cy, r, d.min(), d.max(), np.sqrt(((d - r) ** 2).mean())


for z in (-58.8, -58.3, -57.8, -57.3, -56.8, -56.3):
    s = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if s is None:
        print(f"z {z}: no section")
        continue
    for ey in (40.0, -40.0):
        best = []
        for ent in s.entities:
            P = s.vertices[ent.points][:, :2]
            c = P.mean(0)
            if np.hypot(c[0] - 10.34, c[1] - ey) < 20 and len(P) >= 8:
                best.append(P)
        for P in best:
            cx, cy, r, dmin, dmax, rms = fit(P)
            if r > 30:
                continue
            print(
                f"z {z:6.1f} eye y{ey:+.0f}: n={len(P):4d} centre ({cx:6.2f},{cy:6.2f}) "
                f"D {2 * r:5.2f} rmin {dmin:5.2f} rmax {dmax:5.2f} rms {rms:.3f} "
                f"offset from (10.34,{ey:+.0f}) {np.hypot(cx - 10.34, cy - ey):.2f}"
            )
