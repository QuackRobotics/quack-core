"""Sim (mini_bdx open_duck_mini_v2, metres) vs upstream print/ (mm) STL comparison, plus print-head
shell clearance along the eye axes and exact bezel/bulb centroids in head_assembly (Woz 2026-11-24).
Usage: python3 meshcmp.py <sim_dir> <print_dir> <tools_dir>"""

import sys
import os
import re
import numpy as np
import trimesh

SIM, PR, TL = sys.argv[1:4]
print("== tool mesh references")
for fn in sorted(os.listdir(TL)):
    if fn.endswith(".py"):
        s = open(f"{TL}/{fn}").read()
        refs = sorted(set(re.findall(r"[\w/.-]*(?:odm|mini_bdx|print|quack-sim|playground)[\w/.-]*", s)))
        names = sorted(set(re.findall(r"'(\w+)'\s*[,)]", s)) & {n[:-4] for n in os.listdir(PR) if n.endswith(".stl")})
        if refs or names:
            print(f"  {fn}: paths {refs} | stl names {names}")
print("== same-name STLs: volume cm3 sim / print, sorted extents mm")
for fn in sorted(os.listdir(PR)):
    if not fn.endswith(".stl") or not os.path.exists(f"{SIM}/{fn}"):
        continue
    a = trimesh.load(f"{SIM}/{fn}", force="mesh")
    a.apply_scale(1000)
    b = trimesh.load(f"{PR}/{fn}", force="mesh")
    dv = b.volume / 1000 - a.volume / 1000
    flag = "" if abs(dv) < 0.05 and np.allclose(np.sort(a.extents), np.sort(b.extents), atol=0.05) else "  <-- DIFFERS"
    print(
        f"  {fn:32s} {a.volume / 1000:8.3f} / {b.volume / 1000:8.3f} (d {dv:+.3f}) "
        f"{np.sort(a.extents).round(2).tolist()} / {np.sort(b.extents).round(2).tolist()}{flag}"
    )
print("== print head shell within r<16 of each eye axis, z -56..+100 (ha frame)")
T = np.eye(4)
T[:3, :3] = [[0, 0, 1], [0, 1, 0], [-1, 0, 0]]
T[:3, 3] = [-129.06, 0, 60.95]
for nm in ("head",):
    for src, path, sc in (("sim", f"{SIM}/head.stl", 1000), ("print", f"{PR}/head.stl", 1)):
        t = trimesh.load(path, force="mesh")
        t.apply_scale(sc)
        t.apply_transform(T)
        P = np.vstack([t.sample(600000, seed=9), t.vertices])
        for ey in (40.0, -40.0):
            r = np.hypot(P[:, 0] - 10.35, P[:, 1] - ey)
            s = (P[:, 2] > -56.0) & (P[:, 2] < 100) & (r < 16)
            if s.any():
                i = np.argmin(r[s])
                Q = P[s]
                print(
                    f"  {src} y{ey:+.0f}: nearest r {r[s].min():.2f} at z {Q[i, 2]:.1f}; first z with r<16: {Q[:, 2].min():.1f}"
                )
            else:
                print(f"  {src} y{ey:+.0f}: nothing within r 16 for z -56..100")
print("== upstream eye parts in ha frame (print STLs are already placed in the head print frame)")
for b in ("left_eye", "right_eye", "bulb"):
    t = trimesh.load(f"{PR}/{b}.stl", force="mesh")
    t.apply_transform(T)
    c = t.center_mass
    print(
        f"  {b}: vol {t.volume / 1000:.3f} cm3 solid-PLA {t.volume / 1000 * 1.24:.2f} g, centroid {c.round(2).tolist()}, "
        f"z {t.bounds[0][2]:.2f}..{t.bounds[1][2]:.2f}"
    )
