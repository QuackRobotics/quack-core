"""Eye LED + light-tube fit (Woz 2026-11-24). Read-only on quack-sim meshes.
Frame: robot.xml head_assembly, mm, +x up, -z forward. Eye axes along z at (10.34, +-40).
For each head_assembly geom (and child bodies at q=0), sample surface points and report the minimum
radial distance to each eye axis inside z bands. Usage: python3 eyefit3.py <robot_dir>"""

import sys
import xml.etree.ElementTree as ET
import numpy as np
import trimesh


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


def load_parts(D):
    """Sample every head_assembly mesh, plus child bodies at q=0, in the head_assembly frame (mm)."""
    root = ET.parse(f"{D}/robot.xml").getroot()
    files = {m.get("name"): m.get("file") for m in root.iter("mesh")}
    ha = next(b for b in root.iter("body") if b.get("name") == "head_assembly")
    parts = []

    def walk(body, Rb, pb, top):
        for g in body.findall("geom"):
            if not g.get("mesh"):
                continue
            m = trimesh.load(f"{D}/{files[g.get('mesh')]}", force="mesh")
            Rg = Rb @ R(f(g.get("quat"), "1 0 0 0"))
            pg = pb + Rb @ f(g.get("pos"), "0 0 0")
            V = (m.vertices @ Rg.T + pg) * 1000
            mm = trimesh.Trimesh(V, m.faces, process=False)
            n = int(min(4e6, max(2e4, mm.area / 0.04)))
            P, _ = trimesh.sample.sample_surface(mm, n, seed=1)
            P = np.vstack([P, V])
            parts.append((f"{body.get('name')}/{g.get('mesh')}", P))
        for c in body.findall("body"):
            Rc = Rb @ R(f(c.get("quat"), "1 0 0 0"))
            pc = pb + Rb @ f(c.get("pos"), "0 0 0")
            walk(c, Rc, pc, False)

    walk(ha, np.eye(3), np.zeros(3), True)
    return parts


def main(D):
    parts = load_parts(D)
    bands = [
        (-59.05, -56.1, "front wall"),
        (-56.1, -48.5, "disc rear .. tip(min)"),
        (-48.5, -44.5, "LED tip window"),
        (-44.5, -36.6, "LED body+flange"),
        (-36.6, -35.1, "epoxy meniscus"),
        (-35.1, -28.0, "leads/solder/wire exit"),
    ]
    for ey in (40.0, -40.0):
        print(f"== eye y={ey:+.0f}, axis x=10.34")
        for lab, P in parts:
            r = np.hypot(P[:, 0] - 10.34, P[:, 1] - ey)
            out = []
            for z0, z1, bn in bands:
                k = (P[:, 2] >= z0) & (P[:, 2] < z1)
                if k.any():
                    i = np.argmin(np.where(k, r, np.inf))
                    out.append(f"{bn}: {r[i]:.1f} @({P[i, 0]:.1f},{P[i, 1]:.1f},{P[i, 2]:.1f})")
            if out:
                print(" ", lab, "|", "; ".join(out))
        allP = np.vstack([P for _, P in parts])
        r = np.hypot(allP[:, 0] - 10.34, allP[:, 1] - ey)
        for rad in (3.0, 6.0, 9.0, 12.5, 14.0):
            k = r < rad
            zs = allP[k, 2]
            print(
                f"  free length r<{rad}: first obstacle behind z -56.1 at z =",
                f"{zs[zs > -56.1].min():.1f}" if (zs > -56.1).any() else "none",
            )
    for lab, P in parts:
        print("bbox", lab, np.round(P.min(0), 1), np.round(P.max(0), 1))


if __name__ == "__main__":
    main(sys.argv[1])
