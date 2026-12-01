"""Upstream eye parts: extents, volume, solid-PLA mass, and radial profile (Woz 2026-11-24).
Usage: python3 eyeparts.py <print_dir>"""

import sys
import os
import numpy as np
import trimesh

D = sys.argv[1]
print(
    "files:",
    sorted(n for n in os.listdir(D) if any(k in n.lower() for k in ("eye", "bulb", "glass", "lens", "diffus"))),
)
for n in ("bulb", "left_eye", "right_eye"):
    m = trimesh.load(f"{D}/{n}.stl", force="mesh")
    e = m.extents
    ax = int(np.argmin(e))
    other = [i for i in range(3) if i != ax]
    c = m.bounds.mean(0)
    r = np.hypot(m.vertices[:, other[0]] - c[other[0]], m.vertices[:, other[1]] - c[other[1]])
    print(
        f"{n}: extents {e.round(2)} thin axis {ax} watertight {m.is_watertight} "
        f"vol {m.volume / 1000:.3f} cm3 -> {m.volume / 1000 * 1.24:.2f} g PLA | "
        f"radial r min {r.min():.2f} max {r.max():.2f} about bbox centre"
    )
