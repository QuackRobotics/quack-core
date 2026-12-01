"""LED mount fit at Luxo's 10.55 mm tip-to-disc gap (Chief 2026-11-24 15:53). Read-only.
Frame: robot.xml head_assembly, mm, -z forward, eye axes at (10.35, +-40). Shell = print/head.stl +
print/left_eye.stl + right_eye.stl (head geom transform); other head_assembly parts from robot.xml at q=0.
LED: C513A-MSN tip->flange base 7.6, epoxy 1.5 (CLD-CT1042 rev12 p.14). Usage: python3 ledfit.py <robot_dir> <print_dir>"""

import sys
import xml.etree.ElementTree as ET
import numpy as np
import trimesh

D, PR = sys.argv[1:3]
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


def pts(V, F):
    m = trimesh.Trimesh(V, F, process=False)
    P, _ = trimesh.sample.sample_surface(m, int(min(4e6, max(2e4, m.area / 0.04))), seed=1)
    return np.vstack([P, V])


ha = next(b for b in root.iter("body") if b.get("name") == "head_assembly")
g = next(g for g in ha.findall("geom") if g.get("mesh") == "head")
Rh, ph = R(f(g.get("quat"), "1 0 0 0")), f(g.get("pos"), "0 0 0") * 1000
parts = []
for n in ("head", "left_eye", "right_eye"):
    m = trimesh.load(f"{PR}/{n}.stl", force="mesh")
    parts.append(("print/" + n, pts(m.vertices @ Rh.T + ph, m.faces)))


def walk(body, Rb, pb):
    for gg in body.findall("geom"):
        if not gg.get("mesh") or (body is ha and gg.get("mesh") == "head"):
            continue
        m = trimesh.load(f"{D}/{files[gg.get('mesh')]}", force="mesh")
        Rg = Rb @ R(f(gg.get("quat"), "1 0 0 0"))
        pg = pb + Rb @ f(gg.get("pos"), "0 0 0")
        parts.append((f"{body.get('name')}/{gg.get('mesh')}", pts((m.vertices @ Rg.T + pg) * 1000, m.faces)))
    for c in body.findall("body"):
        walk(c, Rb @ R(f(c.get("quat"), "1 0 0 0")), pb + Rb @ f(c.get("pos"), "0 0 0"))


walk(ha, np.eye(3), np.zeros(3))
LED = {40.0: (-59.80, -49.25), -40.0: (-63.65, -53.10)}  # (disc rear on ledge, LED tip)
for ey, (zd, zt) in LED.items():
    zf, ze = zt + 7.6, zt + 7.6 + 1.5
    print(f"== y{ey:+.0f}: disc rear {zd}, tip {zt}, gap {zt - zd:.2f}, flange base {zf:.2f}, epoxy {ze:.2f}")
    bands = [
        (zd, zt, "disc rear..tip (light path)"),
        (zt, zf, "LED body+flange"),
        (zf, ze, "epoxy"),
        (ze, ze + 8, "leads/wire exit 8 mm"),
        (-56.05, -40.0, "window z -56..-40"),
    ]
    allP = np.vstack([P for _, P in parts])
    r = np.hypot(allP[:, 0] - 10.35, allP[:, 1] - ey)
    for z0, z1, bn in bands:
        k = (allP[:, 2] >= z0) & (allP[:, 2] < z1)
        if not k.any():
            print(f"  {bn}: no material")
            continue
        i = np.argmin(np.where(k, r, np.inf))
        who = next(lab for lab, P in parts if np.any(np.all(np.isclose(P, allP[i]), 1)))
        print(f"  {bn}: min r {r[i]:.2f} @ ({allP[i, 0]:.1f},{allP[i, 1]:.1f},{allP[i, 2]:.1f}) {who}")
    for rad in (3.0, 6.0, 9.0, 12.5, 13.7, 16.0):
        zs = allP[(r < rad) & (allP[:, 2] > -56.05), 2]
        print(f"  r<{rad}: first material behind wall inner face at z", f"{zs.min():.1f}" if len(zs) else "none")
print("mount z offset L-R:", round(LED[40.0][1] - LED[-40.0][1], 2), "mm; axes 80 mm apart in y")
