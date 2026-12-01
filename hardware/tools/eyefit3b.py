"""Hole-edge and radial sweep on top of eyefit3.py (Woz 2026-11-24). Usage: python3 eyefit3b.py <robot_dir>"""

import os

import numpy as np

_ns = {}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "eyefit3.py")).read().split("bands = [")[0], _ns)
parts = _ns["parts"]

allP = np.vstack([P for _, P in parts])
labs = np.concatenate([[lab] * len(P) for lab, P in parts])
for ey in (40.0, -40.0):
    print(f"== eye y={ey:+.0f}")
    dx, dy = allP[:, 0] - 10.34, allP[:, 1] - ey
    r = np.hypot(dx, dy)
    th = np.degrees(np.arctan2(dy, dx))
    w = (allP[:, 2] > -59.1) & (allP[:, 2] < -56.0) & (r < 20)
    for a in range(-180, 180, 30):
        k = w & (np.abs(((th - a + 180) % 360) - 180) < 15)
        print(f"  hole edge dir {a:+4d} deg: r_min {r[k].min():.2f}" if k.any() else f"  dir {a}: none")
    for rad in (6.0, 9.0, 12.0, 14.0, 15.0, 17.0):
        k = (r < rad) & (allP[:, 2] > -55.9)
        if k.any():
            i = np.argmin(np.where(k, allP[:, 2], np.inf))
            print(f"  r<{rad}: first obstacle z {allP[i, 2]:.1f} ({labs[i]}, x {allP[i, 0]:.1f} y {allP[i, 1]:.1f})")
